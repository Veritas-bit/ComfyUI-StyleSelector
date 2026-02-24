import os
import json

class MyUnifiedSelector:
    # Кэши для всех типов данных
    _style_cache = {}
    _char_cache = {}
    _age_cache = {}
    _bg_cache = {}
    
    @classmethod
    def INPUT_TYPES(cls):
        STYLES_DIR = os.path.join(os.path.dirname(__file__), "styles")
        
        # === STYLE PACKS ===
        style_files = []
        if os.path.exists(STYLES_DIR):
            for fn in os.listdir(STYLES_DIR):
                if fn.endswith(".json") and fn.startswith("Styles_"):
                    style_files.append(fn[:-5])
        if not style_files:
            style_files = ["no_styles_found"]
        
        # === CHAR PACKS ===
        char_files = []
        if os.path.exists(STYLES_DIR):
            for fn in os.listdir(STYLES_DIR):
                if fn.endswith(".json") and fn.startswith("Chars_"):
                    char_files.append(fn[:-5])
        if not char_files:
            char_files = ["no_chars_found"]
        
        # === BACKGROUND PACKS ===
        bg_files = []
        if os.path.exists(STYLES_DIR):
            for fn in os.listdir(STYLES_DIR):
                if fn.endswith(".json") and fn.startswith("Backgrounds_"):
                    bg_files.append(fn[:-5])
        if not bg_files:
            bg_files = ["no_backgrounds_found"]
        
        # === AGE CATEGORIES ===
        age_categories = ["6-10 лет", "11-15 лет", "16-19 лет", "20-24 лет", "25-30 лет"]
        
        # === INITIAL STYLES ===
        all_styles = []
        if style_files and style_files[0] != "no_styles_found":
            try:
                json_path = os.path.join(STYLES_DIR, f"{style_files[0]}.json")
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
                print(f"[UnifiedSelector] Error loading initial styles: {e}")
                all_styles = ["error_loading_styles"]
        if not all_styles:
            all_styles = ["no_styles"]
        
        # === INITIAL CHARS ===
        all_chars = []
        if char_files and char_files[0] != "no_chars_found":
            try:
                json_path = os.path.join(STYLES_DIR, f"{char_files[0]}.json")
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and "categories" in data:
                        for category_name, chars_list in data["categories"].items():
                            for char in chars_list:
                                if isinstance(char, dict) and "name" in char:
                                    all_chars.append(char["name"])
                    elif isinstance(data, list):
                        for char in data:
                            if isinstance(char, dict) and "name" in char:
                                all_chars.append(char["name"])
            except Exception as e:
                print(f"[UnifiedSelector] Error loading initial chars: {e}")
                all_chars = ["error_loading_chars"]
        if not all_chars:
            all_chars = ["no_chars"]
        
        # === INITIAL BACKGROUNDS ===
        all_backgrounds = []
        if bg_files and bg_files[0] != "no_backgrounds_found":
            try:
                json_path = os.path.join(STYLES_DIR, f"{bg_files[0]}.json")
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and "categories" in data:
                        for category_name, bg_list in data["categories"].items():
                            for bg in bg_list:
                                if isinstance(bg, dict) and "name" in bg:
                                    all_backgrounds.append(bg["name"])
                    elif isinstance(data, list):
                        for bg in data:
                            if isinstance(bg, dict) and "name" in bg:
                                all_backgrounds.append(bg["name"])
            except Exception as e:
                print(f"[UnifiedSelector] Error loading initial backgrounds: {e}")
                all_backgrounds = ["error_loading_backgrounds"]
        if not all_backgrounds:
            all_backgrounds = ["no_backgrounds"]
        
        return {
            "required": {
                # Character Selector
                "char_pack": (char_files, {"default": char_files[0]}),
                "selected_char": (all_chars, {"default": all_chars[0]}),
                "enable_char": ("BOOLEAN", {"default": True, "label_on": "Enabled", "label_off": "Disabled"}),
                
                # Style Selector
                "style_pack": (style_files, {"default": style_files[0]}),
                "selected_style": (all_styles, {"default": all_styles[0]}),
                "enable_style": ("BOOLEAN", {"default": True, "label_on": "Enabled", "label_off": "Disabled"}),
                
                # Age Selector
                "selected_age": (age_categories, {"default": "16-19 лет"}),
                "enable_age": ("BOOLEAN", {"default": False, "label_on": "Enabled", "label_off": "Disabled"}),
                
                # Background Selector
                "bg_pack": (bg_files, {"default": bg_files[0]}),
                "selected_background": (all_backgrounds, {"default": all_backgrounds[0]}),
                "enable_background": ("BOOLEAN", {"default": False, "label_on": "Enabled", "label_off": "Disabled"}),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "BOOLEAN", "BOOLEAN", "BOOLEAN", "BOOLEAN")
    RETURN_NAMES = ("char_prompt", "style_prompt", "age_prompt", "bg_prompt", "char_enabled", "style_enabled", "age_enabled", "bg_enabled")
    FUNCTION = "get_prompts"
    CATEGORY = "utils/prompt"

    @classmethod
    def get_current_items(cls, pack_name, item_type):
        """Получаем актуальный список элементов для выбранного пакета"""
        if pack_name in ["no_styles_found", "no_chars_found", "no_backgrounds_found"]:
            return []
        
        cache_key = f"{item_type}_{pack_name}"
        if item_type == "style" and cache_key in cls._style_cache:
            return cls._style_cache[cache_key]
        elif item_type == "char" and cache_key in cls._char_cache:
            return cls._char_cache[cache_key]
        elif item_type == "bg" and cache_key in cls._bg_cache:
            return cls._bg_cache[cache_key]
        
        STYLES_DIR = os.path.join(os.path.dirname(__file__), "styles")
        json_path = os.path.join(STYLES_DIR, f"{pack_name}.json")
        
        if not os.path.exists(json_path):
            return []
        
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            items = []
            if isinstance(data, dict) and "categories" in data:
                for category_name, items_list in data["categories"].items():
                    for item in items_list:
                        if isinstance(item, dict) and "name" in item:
                            items.append(item["name"])
            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, dict) and "name" in item:
                        items.append(item["name"])
            
            if item_type == "style":
                cls._style_cache[cache_key] = items
            elif item_type == "char":
                cls._char_cache[cache_key] = items
            elif item_type == "bg":
                cls._bg_cache[cache_key] = items
            
            return items
            
        except Exception as e:
            print(f"[UnifiedSelector] Error loading {item_type} for {pack_name}: {e}")
            return []

    @classmethod
    def VALIDATE_INPUTS(cls, char_pack, selected_char, style_pack, selected_style, bg_pack, selected_background, selected_age, **kwargs):
        """Проверяем, что выбранные элементы есть в текущих пакетах"""
        errors = []
        
        if char_pack != "no_chars_found" and selected_char not in ["no_chars", "error_loading_chars"]:
            current_chars = cls.get_current_items(char_pack, "char")
            if current_chars and selected_char not in current_chars:
                errors.append(f"Char '{selected_char}' not found in '{char_pack}'")
        
        if style_pack != "no_styles_found" and selected_style not in ["no_styles", "error_loading_styles"]:
            current_styles = cls.get_current_items(style_pack, "style")
            if current_styles and selected_style not in current_styles:
                errors.append(f"Style '{selected_style}' not found in '{style_pack}'")
        
        if bg_pack != "no_backgrounds_found" and selected_background not in ["no_backgrounds", "error_loading_backgrounds"]:
            current_bgs = cls.get_current_items(bg_pack, "bg")
            if current_bgs and selected_background not in current_bgs:
                errors.append(f"Background '{selected_background}' not found in '{bg_pack}'")
        
        if selected_age not in ["6-10 лет", "11-15 лет", "16-19 лет", "20-24 лет", "25-30 лет"]:
            errors.append(f"Invalid age category: {selected_age}")
        
        if errors:
            return " | ".join(errors)
        
        return True

    def get_prompts(self, char_pack, selected_char, enable_char, style_pack, selected_style, enable_style, selected_age, enable_age, bg_pack, selected_background, enable_background, unique_id=None, extra_pnginfo=None, **kwargs):
        STYLES_DIR = os.path.join(os.path.dirname(__file__), "styles")
        
        char_prompt = ""
        style_prompt = ""
        age_prompt = ""
        bg_prompt = ""
        
        # === CHARACTER PROMPT ===
        if enable_char and char_pack != "no_chars_found" and selected_char not in ["no_chars", "error_loading_chars"]:
            json_path = os.path.join(STYLES_DIR, f"{char_pack}.json")
            if os.path.exists(json_path):
                try:
                    with open(json_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    if isinstance(data, dict) and "categories" in data:
                        for category_name, chars_list in data["categories"].items():
                            for char in chars_list:
                                if isinstance(char, dict) and char.get("name") == selected_char:
                                    char_prompt = char.get("prompt", "")
                                    break
                except Exception as e:
                    print(f"[UnifiedSelector] Error loading char: {e}")
        
        # === STYLE PROMPT ===
        if enable_style and style_pack != "no_styles_found" and selected_style not in ["no_styles", "error_loading_styles"]:
            json_path = os.path.join(STYLES_DIR, f"{style_pack}.json")
            if os.path.exists(json_path):
                try:
                    with open(json_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    if isinstance(data, dict) and "categories" in data:
                        for category_name, styles_list in data["categories"].items():
                            for style in styles_list:
                                if isinstance(style, dict) and style.get("name") == selected_style:
                                    style_prompt = style.get("prompt", "")
                                    break
                except Exception as e:
                    print(f"[UnifiedSelector] Error loading style: {e}")
        
        # === AGE PROMPT ===
        if enable_age and selected_age:
            age_prompts = {
                "6-10 лет": "young child age 6-10 years old, youthful childish facial features, round soft face shape, large expressive eyes, small delicate nose, innocent pure expression, smooth youthful skin texture, petite small body frame, childlike proportions, adorable youthful appearance",
                "11-15 лет": "teenager age 11-15 years old, youthful adolescent facial features, soft developing face shape, bright expressive eyes, delicate nose, innocent teenage expression, smooth youthful skin texture, slender developing body frame, teenage proportions, youthful appearance",
                "16-19 лет": "young adult age 16-19 years old, mature youthful facial features, defined face shape, bright confident eyes, refined nose, confident young adult expression, smooth clear skin texture, slender athletic body frame, young adult proportions, vibrant youthful appearance",
                "20-24 лет": "adult age 20-24 years old, mature facial features, well-defined face shape, confident expressive eyes, refined nose, confident adult expression, smooth healthy skin texture, fit adult body frame, adult proportions, prime youthful appearance",
                "25-30 лет": "adult age 25-30 years old, fully mature facial features, defined face shape, experienced expressive eyes, refined nose, confident mature expression, healthy skin texture with subtle character, fit adult body frame, adult proportions, prime adult appearance"
            }
            age_prompt = age_prompts.get(selected_age, "")
        
        # === BACKGROUND PROMPT ===
        if enable_background and bg_pack != "no_backgrounds_found" and selected_background not in ["no_backgrounds", "error_loading_backgrounds"]:
            json_path = os.path.join(STYLES_DIR, f"{bg_pack}.json")
            if os.path.exists(json_path):
                try:
                    with open(json_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    if isinstance(data, dict) and "categories" in data:
                        for category_name, bg_list in data["categories"].items():
                            for bg in bg_list:
                                if isinstance(bg, dict) and bg.get("name") == selected_background:
                                    bg_prompt = bg.get("prompt", "")
                                    break
                except Exception as e:
                    print(f"[UnifiedSelector] Error loading background: {e}")
        
        return (char_prompt, style_prompt, age_prompt, bg_prompt, enable_char, enable_style, enable_age, enable_background)


NODE_CLASS_MAPPINGS = {
    "MyUnifiedSelector": MyUnifiedSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MyUnifiedSelector": "🎨 Unified Character/Style/Age/Background Selector",
}

WEB_DIRECTORY = "./js"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]