"""Short-lived MongoDB instance for Comparator runtime tests."""
import hashlib
import json
import secrets
from contextlib import contextmanager
from dataclasses import dataclass
from uuid import uuid4
from testcontainers.core.container import DockerContainer
from bson import BSON
from bson.codec_options import CodecOptions
from bson.raw_bson import RawBSONDocument
from pymongo import MongoClient
from pymongo.database import Database

DATABASE = "basic_tests"
IMAGE = "mongo:8.0"

@dataclass(frozen=True)
class SeededInstance:
    """A read-only database handle and the identity of its running container and image."""
    name: str
    database: Database
    image_id: str

@contextmanager
def seeded_instance(image, seed):
    """Load a MongoDB image with a dataset seed and yield a handle to the seeded database."""
    name = "comparator-" + uuid4().hex
    password = secrets.token_hex(24)
    reader_password = secrets.token_hex(24)
    container = (DockerContainer(image)
                 .with_name(name)
                 .with_env("MONGO_INITDB_ROOT_USERNAME", "bootstrap")
                 .with_env("MONGO_INITDB_ROOT_PASSWORD", password)
                 .with_bind_ports(27017, ("127.0.0.1", None))
                 .with_command(["mongod", "--noscripting", "--wiredTigerCacheSizeGB", "0.25"])
                 .with_kwargs(mem_limit="768m", nano_cpus=1_000_000_000, pids_limit=256,
                              tmpfs={"/data/db": "rw,size=512m", "/data/configdb": "rw,size=64m"}))
    with container:
        port = container.get_exposed_port(27017)
        options = dict(host="127.0.0.1", port=port, directConnection=True,
                       connectTimeoutMS=2000, serverSelectionTimeoutMS=45000, socketTimeoutMS=15000)
        with MongoClient(**options, username="bootstrap", password=password, authSource="admin") as admin:
            admin.admin.command("ping")
            # Load the seed script into the database and create a read-only user for evaluation.
            setup = ('db = db.getSiblingDB("admin"); db.auth("bootstrap", process.env.MONGO_INITDB_ROOT_PASSWORD);'
                     + 'db = db.getSiblingDB(' + json.dumps(DATABASE) + ');\n' + seed)
            result = container.exec(["mongosh", "--quiet", "--norc", "--eval", setup])
            if result.exit_code:
                raise RuntimeError("MongoDB seed failed: " + result.output.decode(errors="replace"))
            admin[DATABASE].command("createUser", "evaluator", pwd=reader_password,
                                    roles=[{"role": "read", "db": DATABASE}])
        # Yield a read-only handle to the seeded database.
        with MongoClient(**options, username="evaluator", password=reader_password, authSource=DATABASE) as reader:
            yield SeededInstance(name, reader[DATABASE], container.get_wrapped_container().attrs["Image"])

def database_state(db):
    """Hash the inventory of a database, including document counts and SHA256 digests of their BSON representations."""
    state = {}
    raw = CodecOptions(document_class=RawBSONDocument)
    for info in db.list_collections():
        name = info["name"]
        coll = db[name]
        digest = hashlib.sha256()
        count = 0
        for document in coll.with_options(codec_options=raw).find().sort("_id", 1):
            digest.update(document.raw)
            count += 1
        metadata = {"type": info["type"], "options": info["options"],
                    "indexes": sorted(coll.list_indexes(), key=lambda idx: idx["name"])}
        state[name] = {"documents": count, "dataSha256": digest.hexdigest(),
                       "metadataSha256": hashlib.sha256(BSON.encode(metadata)).hexdigest()}
    return state
