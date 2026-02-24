import { app } from "/scripts/app.js";

app.registerExtension({
    name: "UnifiedSelector.AllInOne",
    
    async beforeRegisterNodeDef(nodeType, nodeData) {
        // Поддерживаем только объединённую ноду
        if (nodeData.name !== "MyUnifiedSelector") {
            console.log("[UnifiedSelector] Skipping unsupported node:", nodeData.name);
            return;
        }
        
        console.log("[UnifiedSelector] Setting up for:", nodeData.name);
        
        const originalOnNodeCreated = nodeType.prototype.onNodeCreated;
        
        nodeType.prototype.onNodeCreated = async function() {
            if (originalOnNodeCreated) {
                await originalOnNodeCreated.apply(this);
            }
            
            console.log(`[UnifiedSelector] Node "${nodeData.name}" created`);
            
            // === FIND ALL WIDGETS ===
            const charPackWidget = this.widgets.find(w => w.name === "char_pack");
            const selectedCharWidget = this.widgets.find(w => w.name === "selected_char");
            const enableCharWidget = this.widgets.find(w => w.name === "enable_char");
            
            const stylePackWidget = this.widgets.find(w => w.name === "style_pack");
            const selectedStyleWidget = this.widgets.find(w => w.name === "selected_style");
            const enableStyleWidget = this.widgets.find(w => w.name === "enable_style");
            
            const selectedAgeWidget = this.widgets.find(w => w.name === "selected_age");
            const enableAgeWidget = this.widgets.find(w => w.name === "enable_age");
            
            const bgPackWidget = this.widgets.find(w => w.name === "bg_pack");
            const selectedBgWidget = this.widgets.find(w => w.name === "selected_background");
            const enableBgWidget = this.widgets.find(w => w.name === "enable_background");
            
            if (!charPackWidget || !selectedCharWidget || !stylePackWidget || !selectedStyleWidget) {
                console.error("[UnifiedSelector] Required widget(s) missing");
                return;
            }
            
            // === LOAD ITEMS FUNCTION ===
            const loadItemsForPack = async (packName, itemType) => {
                if (!packName || packName === "no_styles_found" || packName === "no_chars_found" || packName === "no_backgrounds_found") {
                    return [];
                }
                
                try {
                    const url = `/view?filename=${encodeURIComponent(packName)}.json&subfolder=ComfyUI-StyleSelector/styles&type=input`;
                    const response = await fetch(url);
                    
                    if (!response.ok) {
                        console.error(`[UnifiedSelector] Failed to load ${packName}.json: ${response.status}`);
                        return [];
                    }
                    
                    const data = await response.json();
                    const items = [];
                    
                    if (Array.isArray(data)) {
                        data.forEach(it => { if (it && it.name) items.push(it.name); });
                    } else if (data && typeof data === "object") {
                        if (Array.isArray(data.categories)) {
                            data.categories.forEach(cat => {
                                if (Array.isArray(cat)) cat.forEach(it => { if (it && it.name) items.push(it.name); });
                            });
                        } else {
                            for (const catKey in data.categories) {
                                const cat = data.categories[catKey];
                                if (Array.isArray(cat)) cat.forEach(it => { if (it && it.name) items.push(it.name); });
                            }
                        }
                    }
                    
                    console.log(`[UnifiedSelector] Loaded ${items.length} ${itemType} for pack "${packName}"`);
                    return items;
                } catch (err) {
                    console.error("[UnifiedSelector] Loading error:", err);
                    return [];
                }
            };
            
            // === UPDATE OPTIONS FUNCTIONS ===
            const updateCharOptions = async () => {
                const currentPack = charPackWidget.value;
                const items = await loadItemsForPack(currentPack, "chars");
                
                if (items.length) {
                    selectedCharWidget.options.values = items;
                    if (!items.includes(selectedCharWidget.value)) {
                        selectedCharWidget.value = items[0];
                    }
                } else {
                    selectedCharWidget.options.values = ["no_chars"];
                    selectedCharWidget.value = "no_chars";
                }
                
                if (selectedCharWidget.callback) {
                    selectedCharWidget.callback(selectedCharWidget.value);
                }
                
                if (this.setDirtyCanvas) {
                    this.setDirtyCanvas(true, true);
                }
            };
            
            const updateStyleOptions = async () => {
                const currentPack = stylePackWidget.value;
                const items = await loadItemsForPack(currentPack, "styles");
                
                if (items.length) {
                    selectedStyleWidget.options.values = items;
                    if (!items.includes(selectedStyleWidget.value)) {
                        selectedStyleWidget.value = items[0];
                    }
                } else {
                    selectedStyleWidget.options.values = ["no_styles"];
                    selectedStyleWidget.value = "no_styles";
                }
                
                if (selectedStyleWidget.callback) {
                    selectedStyleWidget.callback(selectedStyleWidget.value);
                }
                
                if (this.setDirtyCanvas) {
                    this.setDirtyCanvas(true, true);
                }
            };
            
            const updateBgOptions = async () => {
                const currentPack = bgPackWidget.value;
                const items = await loadItemsForPack(currentPack, "backgrounds");
                
                if (items.length) {
                    selectedBgWidget.options.values = items;
                    if (!items.includes(selectedBgWidget.value)) {
                        selectedBgWidget.value = items[0];
                    }
                } else {
                    selectedBgWidget.options.values = ["no_backgrounds"];
                    selectedBgWidget.value = "no_backgrounds";
                }
                
                if (selectedBgWidget.callback) {
                    selectedBgWidget.callback(selectedBgWidget.value);
                }
                
                if (this.setDirtyCanvas) {
                    this.setDirtyCanvas(true, true);
                }
            };
            
            // === PACK CHANGE CALLBACKS ===
            const originalCharPackCallback = charPackWidget.callback;
            charPackWidget.callback = async (value) => {
                if (originalCharPackCallback) {
                    originalCharPackCallback(value);
                }
                console.log(`[UnifiedSelector] Char pack changed to "${value}"`);
                await updateCharOptions();
            };
            
            const originalStylePackCallback = stylePackWidget.callback;
            stylePackWidget.callback = async (value) => {
                if (originalStylePackCallback) {
                    originalStylePackCallback(value);
                }
                console.log(`[UnifiedSelector] Style pack changed to "${value}"`);
                await updateStyleOptions();
            };
            
            const originalBgPackCallback = bgPackWidget.callback;
            bgPackWidget.callback = async (value) => {
                if (originalBgPackCallback) {
                    originalBgPackCallback(value);
                }
                console.log(`[UnifiedSelector] Background pack changed to "${value}"`);
                await updateBgOptions();
            };
            
            // === ENABLE TOGGLE VISUAL FEEDBACK ===
            const setupEnableToggle = (enableWidget, selectedWidget, label) => {
                const originalCallback = enableWidget.callback;
                enableWidget.callback = (value) => {
                    if (originalCallback) {
                        originalCallback(value);
                    }
                    
                    // Visual feedback - dim when disabled
                    if (selectedWidget.element) {
                        selectedWidget.element.style.opacity = value ? "1" : "0.5";
                        selectedWidget.element.style.pointerEvents = value ? "auto" : "none";
                    }
                    
                    console.log(`[UnifiedSelector] ${label} ${value ? "enabled" : "disabled"}`);
                    
                    if (this.setDirtyCanvas) {
                        this.setDirtyCanvas(true, true);
                    }
                };
            };
            
            setupEnableToggle(enableCharWidget, selectedCharWidget, "Character");
            setupEnableToggle(enableStyleWidget, selectedStyleWidget, "Style");
            setupEnableToggle(enableAgeWidget, selectedAgeWidget, "Age");
            setupEnableToggle(enableBgWidget, selectedBgWidget, "Background");
            
            // === INITIAL LOAD ===
            setTimeout(async () => {
                console.log(`[UnifiedSelector] "${nodeData.name}" – initial update`);
                await updateCharOptions();
                await updateStyleOptions();
                await updateBgOptions();
            }, 100);
        };
    }
});