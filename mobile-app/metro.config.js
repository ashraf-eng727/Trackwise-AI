const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);

// Bypass node:sea resolution error in Node v22+ and older Expo CLI
config.resolver.resolveRequest = (context, moduleName, platform) => {
    if (moduleName === 'node:sea') {
        return {
            type: 'empty',
        };
    }
    return context.resolveRequest(context, moduleName, platform);
};

module.exports = config;
