import os
import json
import folder_paths


class ComfyStyleSelector:
    @classmethod
    def INPUT_TYPES(cls):
        # Используем system path для доступа к файлам
        base_dirs = folder_paths.base_path
        custom_nodes_dir = os.path.join(base_dirs, "custom_nodes")
        my_node_dir = os.path.join(custom_nodes_dir, "ComfyUI-StyleSelector")
        styles_dir = os.path.join(my_node_dir, "styles")
        
        print(f"[StyleSelector] Looking for styles in: {styles_dir}")
        
        style_files = []
        if os.path.exists(styles_dir):
            for fn in os.listdir(styles_dir):
                if fn.endswith(".json"):
                    style_files.append(fn[:-5])
                    print(f"[StyleSelector] Found: {fn}")
        
        if not style_files:
            style_files = ["no_styles_found"]
            print("[StyleSelector] No style files found")
        
        # Загружаем стили из первого файла
        all_styles = []
        if style_files and style_files[0] != "no_styles_found":
            try:
                json_path = os.path.join(styles_dir, f"{style_files[0]}.json")
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    
                    if isinstance(data, dict) and "categories" in data:
                        for category_name, styles_list in data["categories"].items():
                            for style in styles_list:
                                if isinstance(style, dict) and "name" in style:
                                    all_styles.append(style["name"])
                    elif isinstance(data, list):
                        for style in data:
                            if isinstance(style, dict) and "name" in style:
                                all_styles.append(style["name"])
            except Exception as e:
                print(f"[StyleSelector] Error loading initial styles: {e}")
                all_styles = ["error_loading_styles"]
        
        if not all_styles:
            all_styles = ["no_styles"]
        
        print(f"[StyleSelector] Loaded {len(all_styles)} initial styles")
        
        return {
            "required": {
                "style_pack": (style_files, {"default": style_files[0]}),
                "selected_style": (all_styles, {"default": all_styles[0]}),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID",
            },
        }
    
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "get_prompt"
    CATEGORY = "utils/prompt"
    
    def get_prompt(self, style_pack, selected_style, unique_id=None, **kwargs):
        if style_pack == "no_styles_found" or selected_style in ["no_styles", "error_loading_styles"]:
            return ("",)
        
        # Получаем путь к стилям
        base_dirs = folder_paths.base_path
        styles_dir = os.path.join(base_dirs, "custom_nodes", "ComfyUI-StyleSelector", "styles")
        json_path = os.path.join(styles_dir, f"{style_pack}.json")
        
        if not os.path.exists(json_path):
            print(f"[StyleSelector] File not found: {json_path}")
            return ("",)
        
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"[StyleSelector] Error loading JSON: {e}")
            return ("",)
        
        # Ищем выбранный стиль
        if isinstance(data, dict) and "categories" in data:
            for category_name, styles_list in data["categories"].items():
                for style in styles_list:
                    if isinstance(style, dict) and style.get("name") == selected_style:
                        return (style.get("prompt", ""),)
        elif isinstance(data, list):
            for style in data:
                if isinstance(style, dict) and style.get("name") == selected_style:
                    return (style.get("prompt", ""),)
        
        return ("",)


# Создаем функцию для получения абсолютного пути к файлам
def get_absolute_style_path(pack_name):
    import folder_paths
    base_dirs = folder_paths.base_path
    return os.path.join(base_dirs, "custom_nodes", "ComfyUI-StyleSelector", "styles", f"{pack_name}.json")