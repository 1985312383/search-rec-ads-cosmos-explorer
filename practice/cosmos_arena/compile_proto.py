"""Compile cosmos_mesh.proto into Python gRPC stubs with package-safe imports."""

from pathlib import Path
import re
import sys
from grpc_tools import protoc


def compile_proto() -> None:
    root = Path(__file__).resolve().parent
    proto_dir = root / "proto"
    proto_file = proto_dir / "cosmos_mesh.proto"
    init_file = proto_dir / "__init__.py"
    if not init_file.exists():
        init_file.write_text('"""Generated gRPC Protobuf contracts for CosmosArena."""\n', encoding="utf-8")

    rc = protoc.main([
        "grpc_tools.protoc",
        f"-I{proto_dir}",
        f"--python_out={proto_dir}",
        f"--grpc_python_out={proto_dir}",
        str(proto_file),
    ])
    if rc != 0:
        raise RuntimeError(f"protoc failed with exit code {rc}")

    grpc_py = proto_dir / "cosmos_mesh_pb2_grpc.py"
    content = grpc_py.read_text(encoding="utf-8")
    fixed = re.sub(
        r"^import cosmos_mesh_pb2 as cosmos__mesh__pb2",
        "from . import cosmos_mesh_pb2 as cosmos__mesh__pb2",
        content,
        flags=re.MULTILINE,
    )
    grpc_py.write_text(fixed, encoding="utf-8")
    print(f"Successfully compiled {proto_file.name} -> cosmos_mesh_pb2.py & cosmos_mesh_pb2_grpc.py")


if __name__ == "__main__":
    compile_proto()
