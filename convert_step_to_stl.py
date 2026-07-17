import os
from pathlib import Path

import FreeCAD
import Import
import Mesh
import MeshPart


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "STL-3D打印文件"
OUTPUT.mkdir(exist_ok=True)


def is_locked_archive(path: Path) -> bool:
    return "加锁旧版-待删除" in path.parts


def convert(step_path: Path) -> None:
    doc = FreeCAD.newDocument(step_path.stem)
    try:
        Import.insert(str(step_path), doc.Name)
        doc.recompute()

        meshes = []
        for obj in doc.Objects:
            shape = getattr(obj, "Shape", None)
            if shape is None or shape.isNull():
                continue
            mesh = MeshPart.meshFromShape(
                Shape=shape,
                LinearDeflection=0.05,
                AngularDeflection=0.261799,
                Relative=False,
            )
            meshes.append(mesh)

        if not meshes:
            raise RuntimeError(f"No solid shape found in {step_path}")

        combined = Mesh.Mesh()
        for mesh in meshes:
            combined.addMesh(mesh)

        stl_path = OUTPUT / f"{step_path.stem}.stl"
        combined.write(str(stl_path))
        print(f"OK: {step_path} -> {stl_path}")
    finally:
        FreeCAD.closeDocument(doc.Name)


def main() -> None:
    step_files = sorted(
        p
        for p in ROOT.rglob("*")
        if p.is_file()
        and p.suffix.lower() in {".step", ".stp"}
        and not is_locked_archive(p)
    )
    if not step_files:
        raise SystemExit("No STEP files found.")

    for step_file in step_files:
        convert(step_file)


main()
