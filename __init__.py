bl_info = {
    "name": "More Mesh",
    "author": "Custom",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Add > Mesh",
    "description": "Adds extra mesh primitives (bundled STL models) to the Add Mesh menu",
    "category": "Add Mesh",
}

import os
import bpy

# ---------------------------------------------------------------------------
# Hardcoded model catalogue
# Each entry: relative path (from this file), menu label, tooltip description
# ---------------------------------------------------------------------------
MODELS = [
    {
        "file": "models/animals/bunny.stl",
        "name": "Bunny",
        "description": "Stanford bunny mesh",
        "link": "https://graphics.stanford.edu/data/3Dscanrep"
    },
    {
        "file": "models/animals/dragon.stl",
        "name": "Dragon",
        "description": "Stanford dragon mesh",
        "link": "https://graphics.stanford.edu/data/3Dscanrep"
    },
    {
        "file": "models/animals/armadillo.stl",
        "name": "Armadillo",
        "description": "Stanford armadillo mesh",
        "link": "https://graphics.stanford.edu/data/3Dscanrep"
    },
    {
        "file": "models/bust/milos.stl",
        "name": "Venus de Milo",
        "description": "Venus de Milo bust",
        "link": "https://skfb.ly/VOvX"
    },
    {
        "file": "models/bust/helios.stl",
        "name": "Helios",
        "description": "Aesthetic.",
        "link": "https://skfb.ly/6QXtD"
    },
]

# ---------------------------------------------------------------------------
# Dynamically-created operator classes (one per model)
# ---------------------------------------------------------------------------
_addon_dir = os.path.dirname(__file__)
_classes = []


def _make_operator(model_info):
    """Return a new Operator subclass that imports the given STL file."""

    # Sanitise the name for use as bl_idname (lowercase, underscores only)
    safe_name = model_info["name"].lower().replace(" ", "_")
    safe_name = "".join(c if c.isalnum() or c == "_" else "" for c in safe_name)
    idname = f"mesh.extra_{safe_name}"
    filepath = os.path.join(_addon_dir, model_info["file"])

    # Build class attributes dict
    attrs = {
        "bl_idname": idname,
        "bl_label": model_info["name"],
        "bl_description": model_info["description"],
        "bl_options": {"REGISTER", "UNDO"},
        "_filepath": filepath,
    }

    def execute(self, context):
        path = self._filepath
        if not os.path.isfile(path):
            self.report({"ERROR"}, f"Model file not found: {path}")
            return {"CANCELLED"}

        # Blender 4.x moved STL import to wm.stl_import
        if hasattr(bpy.ops.wm, "stl_import"):
            bpy.ops.wm.stl_import(filepath=path)
        else:
            bpy.ops.import_mesh.stl(filepath=path)
        return {"FINISHED"}

    attrs["execute"] = execute

    # Create the class dynamically
    cls = type(f"MESH_OT_extra_{safe_name}", (bpy.types.Operator,), attrs)
    return cls


for _m in MODELS:
    _classes.append(_make_operator(_m))

# ---------------------------------------------------------------------------
# Menu integration
# ---------------------------------------------------------------------------

def _draw_menu(self, context):
    layout = self.layout
    layout.separator()
    for cls in _classes:
        layout.operator(cls.bl_idname, icon="MESH_MONKEY")


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    bpy.types.VIEW3D_MT_mesh_add.append(_draw_menu)


def unregister():
    bpy.types.VIEW3D_MT_mesh_add.remove(_draw_menu)
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
