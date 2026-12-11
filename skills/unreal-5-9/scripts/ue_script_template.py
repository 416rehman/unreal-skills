"""Inspect the editor's worlds and dirty packages through execute_python."""
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
editor_world = editor.get_editor_world()
game_world = editor.get_game_world()
saving = unreal.EditorLoadingAndSavingUtils

{
    "editor_world": editor_world.get_path_name() if editor_world else None,
    "game_world": game_world.get_path_name() if game_world else None,
    "dirty_maps": [package.get_name() for package in saving.get_dirty_map_packages()],
    "dirty_content": [package.get_name() for package in saving.get_dirty_content_packages()],
}
