window.dashExtensions = Object.assign({}, window.dashExtensions, {
    default: {
        function0: function(feature, layer) {
            if (feature.properties && feature.properties.tooltip) {
                layer.bindTooltip(feature.properties.tooltip);
            }
        }
    }
});