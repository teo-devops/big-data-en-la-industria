"""Dos implementaciones del mismo «bus de mensajes»:

- KafkaBus: habla con el broker Apache Kafka real (Docker, localhost:9092).
- LocalBus: un mini-broker en ficheros para quien no pueda usar Docker. Reproduce el
  modelo de Kafka: un topic se divide en particiones; cada partición es un log de solo
  añadir donde cada mensaje tiene un número de posición (offset); cada grupo de
  consumidores guarda hasta qué offset ha procesado. Kafka es, en esencia, esto.

Los scripts del laboratorio solo usan los métodos comunes, así que funcionan igual
con cualquiera de los dos.
"""
import json
import shutil
import time
import zlib
from collections import namedtuple
from pathlib import Path

Mensaje = namedtuple("Mensaje", "topic particion offset clave valor ts")


# ============================================================ Kafka real
class KafkaBus:
    def __init__(self, bootstrap):
        self.bootstrap = bootstrap

    def disponible(self, segundos=3):
        from kafka import KafkaAdminClient
        from kafka.errors import NoBrokersAvailable
        try:
            a = KafkaAdminClient(bootstrap_servers=self.bootstrap, request_timeout_ms=segundos * 1000,
                                 api_version_auto_timeout_ms=segundos * 1000)
            a.close()
            return True
        except (NoBrokersAvailable, Exception):  # noqa: BLE001
            return False

    def _admin(self):
        from kafka import KafkaAdminClient
        return KafkaAdminClient(bootstrap_servers=self.bootstrap)

    def crear_topics(self, spec, reiniciar=False):
        from kafka.admin import NewTopic
        admin = self._admin()
        existentes = set(admin.list_topics())
        if reiniciar:
            borrar = [t for t in spec if t in existentes]
            if borrar:
                admin.delete_topics(borrar)
                for _ in range(30):  # el borrado en Kafka es asíncrono
                    time.sleep(0.5)
                    if not set(borrar) & set(admin.list_topics()):
                        break
            existentes = set(admin.list_topics())
        nuevos = [NewTopic(name=t, num_partitions=n, replication_factor=1) for t, n in spec.items() if t not in existentes]
        if nuevos:
            admin.create_topics(nuevos)
        admin.close()
        return {t: ("creado" if t not in existentes else "ya existía") for t in spec}

    def productor(self):
        return _KafkaProductor(self.bootstrap)

    def consumidor(self, topics, grupo):
        return _KafkaConsumidor(self.bootstrap, topics, grupo)

    def fin_offsets(self, topic):
        from kafka import KafkaConsumer, TopicPartition
        c = KafkaConsumer(bootstrap_servers=self.bootstrap)
        parts = sorted(c.partitions_for_topic(topic) or [])
        fin = c.end_offsets([TopicPartition(topic, p) for p in parts])
        c.close()
        return {tp.partition: off for tp, off in fin.items()}

    def offsets_grupo(self, grupo, topic):
        admin = self._admin()
        try:
            datos = admin.list_consumer_group_offsets(grupo)
        except Exception:  # noqa: BLE001
            datos = {}
        admin.close()
        return {tp.partition: om.offset for tp, om in datos.items() if tp.topic == topic}

    def grupos(self):
        admin = self._admin()
        g = sorted(x[0] for x in admin.list_consumer_groups())
        admin.close()
        return g


class _KafkaProductor:
    def __init__(self, bootstrap):
        from kafka import KafkaProducer
        self.p = KafkaProducer(
            bootstrap_servers=bootstrap,
            key_serializer=lambda k: k.encode("utf-8"),
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
            linger_ms=20, batch_size=128 * 1024, acks="all")
        self.n = {}

    def enviar(self, topic, clave, valor, ts_ms=None):
        # La partición se calcula a partir de la clave con la misma función que el modo local,
        # para que los dos modos den exactamente los mismos resultados.
        if topic not in self.n:
            self.n[topic] = len(self.p.partitions_for(topic))
        self.p.send(topic, key=clave, value=valor, timestamp_ms=ts_ms,
                    partition=LocalBus.particion(clave, self.n[topic]))

    def flush(self):
        self.p.flush()

    def cerrar(self):
        self.p.flush()
        self.p.close()


class _KafkaConsumidor:
    def __init__(self, bootstrap, topics, grupo):
        from kafka import KafkaConsumer
        self.c = KafkaConsumer(
            *topics, bootstrap_servers=bootstrap, group_id=grupo,
            auto_offset_reset="earliest",          # un grupo nuevo empieza por el principio del log
            enable_auto_commit=False,              # confirmamos nosotros, después de procesar
            key_deserializer=lambda k: k.decode("utf-8") if k else None,
            value_deserializer=lambda v: json.loads(v.decode("utf-8")),
            max_poll_records=5000)

    def leer(self, timeout_ms=1000):
        lotes = self.c.poll(timeout_ms=timeout_ms)
        return [Mensaje(r.topic, r.partition, r.offset, r.key, r.value, r.timestamp)
                for registros in lotes.values() for r in registros]

    def confirmar(self, offsets=None):
        """Sin argumentos confirma todo lo leído. Con {(topic, partición): siguiente_offset}, solo eso."""
        if offsets is None:
            self.c.commit()
        else:
            from kafka.structs import OffsetAndMetadata, TopicPartition
            self.c.commit({TopicPartition(t, p): OffsetAndMetadata(o, None, -1) for (t, p), o in offsets.items()})

    def cerrar(self):
        self.c.close()


# ============================================================ Mini-broker local
class LocalBus:
    def __init__(self, carpeta):
        self.base = Path(carpeta)

    def disponible(self, segundos=0):
        return True

    def _meta(self, topic):
        f = self.base / topic / "meta.json"
        if not f.exists():
            raise SystemExit(f"El topic «{topic}» no existe. Ejecuta: python scripts/01_crear_topics.py")
        return json.loads(f.read_text())

    def crear_topics(self, spec, reiniciar=False):
        estado = {}
        for t, n in spec.items():
            d = self.base / t
            if reiniciar and d.exists():
                shutil.rmtree(d)
                for g in (self.base / "_grupos").glob(f"*/{t}-p*.txt"):
                    g.unlink()
            if d.exists():
                estado[t] = "ya existía"
                continue
            d.mkdir(parents=True)
            (d / "meta.json").write_text(json.dumps({"particiones": n}))
            for p in range(n):
                (d / f"p{p}.log").touch()
            estado[t] = "creado"
        return estado

    @staticmethod
    def particion(clave, n):
        # Kafka usa el hash murmur2 de la clave; aquí usamos crc32. La idea es la misma:
        # misma clave -> misma partición -> se conserva el orden de cada sensor.
        return zlib.crc32(clave.encode("utf-8")) % n

    def productor(self):
        return _LocalProductor(self)

    def consumidor(self, topics, grupo):
        return _LocalConsumidor(self, topics, grupo)

    def fin_offsets(self, topic):
        n = self._meta(topic)["particiones"]
        return {p: _contar_lineas(self.base / topic / f"p{p}.log") for p in range(n)}

    def _fichero_grupo(self, grupo, topic, p):
        return self.base / "_grupos" / grupo / f"{topic}-p{p}.txt"

    def offsets_grupo(self, grupo, topic):
        n = self._meta(topic)["particiones"]
        res = {}
        for p in range(n):
            f = self._fichero_grupo(grupo, topic, p)
            if f.exists():
                res[p] = int(f.read_text())
        return res

    def grupos(self):
        d = self.base / "_grupos"
        return sorted(x.name for x in d.iterdir()) if d.exists() else []


def _contar_lineas(f):
    with open(f, "rb") as h:
        return sum(b.count(b"\n") for b in iter(lambda: h.read(1 << 20), b""))


class _LocalProductor:
    def __init__(self, bus):
        self.bus = bus
        self.ficheros, self.siguiente, self.n = {}, {}, {}

    def enviar(self, topic, clave, valor, ts_ms=None):
        if topic not in self.n:
            self.n[topic] = self.bus._meta(topic)["particiones"]
        p = self.bus.particion(clave, self.n[topic])
        k = (topic, p)
        if k not in self.ficheros:
            f = self.bus.base / topic / f"p{p}.log"
            self.siguiente[k] = _contar_lineas(f)
            self.ficheros[k] = open(f, "a", encoding="utf-8")
        reg = {"o": self.siguiente[k], "k": clave, "t": ts_ms or int(time.time() * 1000), "v": valor}
        self.ficheros[k].write(json.dumps(reg, ensure_ascii=False) + "\n")
        self.siguiente[k] += 1

    def flush(self):
        for f in self.ficheros.values():
            f.flush()

    def cerrar(self):
        for f in self.ficheros.values():
            f.close()


class _LocalConsumidor:
    def __init__(self, bus, topics, grupo):
        self.bus, self.grupo = bus, grupo
        self.lectores = {}  # (topic, p) -> [fichero, siguiente_offset]
        for t in topics:
            n = bus._meta(t)["particiones"]
            for p in range(n):
                f = bus._fichero_grupo(grupo, t, p)
                desde = int(f.read_text()) if f.exists() else 0   # grupo nuevo: desde el principio
                h = open(bus.base / t / f"p{p}.log", "r", encoding="utf-8")
                for _ in range(desde):
                    h.readline()
                self.lectores[(t, p)] = [h, desde]

    def leer(self, timeout_ms=1000, maximo=5000):
        limite = time.time() + timeout_ms / 1000
        while True:
            salida = []
            cupo = max(1, maximo // len(self.lectores))       # reparto justo entre particiones
            for (t, p), lector in self.lectores.items():
                h = lector[0]
                leidos = 0
                while leidos < cupo:
                    pos = h.tell()
                    linea = h.readline()
                    if not linea or not linea.endswith("\n"):   # nada nuevo o línea a medio escribir
                        h.seek(pos)
                        break
                    r = json.loads(linea)
                    salida.append(Mensaje(t, p, r["o"], r["k"], r["v"], r["t"]))
                    lector[1] = r["o"] + 1
                    leidos += 1
            if salida or time.time() >= limite:
                return salida
            time.sleep(0.05)

    def confirmar(self, offsets=None):
        if offsets is None:
            offsets = {k: v[1] for k, v in self.lectores.items()}
        for (t, p), o in offsets.items():
            f = self.bus._fichero_grupo(self.grupo, t, p)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(str(o))

    def cerrar(self):
        for h, _ in self.lectores.values():
            h.close()
