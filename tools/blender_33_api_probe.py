"""Non-destructive API availability report for Blender 3.3 project compatibility."""
import bpy
import json

def has_attr(owner, name):
    try:
        return hasattr(owner, name)
    except Exception:
        return False

def enum_values(owner, prop_name):
    try:
        prop = owner.bl_rna.properties.get(prop_name)
        if prop is None:
            return []
        return [item.identifier for item in prop.enum_items]
    except Exception:
        return []

def node_type_available(name):
    return has_attr(bpy.types, name)

scene = bpy.context.scene
report = {
    "blender_version": bpy.app.version_string,
    "version_tuple": list(bpy.app.version),
    "render_engine": getattr(scene.render, "engine", None),
    "render_engines": enum_values(bpy.types.RenderSettings, "engine"),
    "view_transform": getattr(scene.view_settings, "view_transform", None),
    "view_transforms": enum_values(bpy.types.ColorManagedViewSettings, "view_transform"),
    "context_temp_override": has_attr(bpy.context, "temp_override"),
    "node_tree_inputs": has_attr(bpy.types.NodeTree, "inputs"),
    "node_tree_interface": has_attr(bpy.types.NodeTree, "interface"),
    "action_fcurves": has_attr(bpy.types.Action, "fcurves"),
    "action_slots": has_attr(bpy.types.Action, "slots"),
    "material_blend_method": has_attr(bpy.types.Material, "blend_method"),
    "material_shadow_method": has_attr(bpy.types.Material, "shadow_method"),
    "material_surface_render_method": has_attr(bpy.types.Material, "surface_render_method"),
    "image_settings_media_type": has_attr(bpy.types.ImageFormatSettings, "media_type"),
    "mesh_attributes": has_attr(bpy.types.Mesh, "attributes"),
    "mesh_color_attributes": has_attr(bpy.types.Mesh, "color_attributes"),
    "mesh_use_auto_smooth": has_attr(bpy.types.Mesh, "use_auto_smooth"),
    "mesh_corner_normals": has_attr(bpy.types.Mesh, "corner_normals"),
    "scene_use_nodes": has_attr(bpy.types.Scene, "use_nodes"),
    "scene_node_tree": has_attr(bpy.types.Scene, "node_tree"),
    "scene_compositing_node_group": has_attr(bpy.types.Scene, "compositing_node_group"),
    "hair_curves_data": has_attr(bpy.data, "hair_curves"),
    "gpu_init": has_attr(getattr(bpy, "gpu", None), "init"),
    "shader_nodes": {
        name: node_type_available(name)
        for name in [
            "ShaderNodeMix", "ShaderNodeMixRGB", "ShaderNodeMixShader",
            "ShaderNodeSeparateColor", "ShaderNodeCombineColor",
            "ShaderNodeBsdfHairPrincipled"
        ]
    },
    "notes": [
        "This probe reads API availability only; it does not test full operator or script behavior.",
        "A present API symbol does not guarantee identical semantics to Blender 5.x."
    ]
}
print(json.dumps(report, indent=2, sort_keys=True))
