from .style_selector import MyUnifiedSelector

NODE_CLASS_MAPPINGS = {
    "MyUnifiedSelector": MyUnifiedSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MyUnifiedSelector": "🎨 Unified Character/Style/Age/Background Selector",
}

WEB_DIRECTORY = "./js"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]