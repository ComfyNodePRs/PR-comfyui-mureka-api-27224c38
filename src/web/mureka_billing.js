import { app } from "/scripts/app.js";
import { ComfyWidgets } from "/scripts/widgets.js";

app.registerExtension({
    name: "Comfy.MurekaBilling",

    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "Mureka Billing") {
            const onNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function() {
                onNodeCreated ? onNodeCreated.apply(this, []) : void 0;
                const showValueWidget = ComfyWidgets["STRING"](
                    this,
                    "preview",
                    ["STRING", { multiline: true }],
                    app
                ).widget;
                showValueWidget.element.readOnly = true;
                showValueWidget.serialize = false;
            };
            
            const onExecuted = nodeType.prototype.onExecuted;
            nodeType.prototype.onExecuted = function(message) {
                onExecuted === null || onExecuted === void 0 ? void 0 : onExecuted.apply(this, [message]);
                const previewWidget = this.widgets?.find((w) => w.name === "preview");
                if (previewWidget) {
                    previewWidget.value = message.text[0];
                }
            };
        }
    }
});
