package dev.alpineatlas;

import io.papermc.paper.plugin.bootstrap.BootstrapContext;
import io.papermc.paper.plugin.bootstrap.PluginBootstrap;
import io.papermc.paper.datapack.Datapack;
import io.papermc.paper.plugin.lifecycle.event.types.LifecycleEvents;

import java.io.IOException;
import java.net.URISyntaxException;

public final class AtlasBootstrap implements PluginBootstrap {
    private static final String PACK_PATH = "/worldgen_pack";

    @Override
    public void bootstrap(final BootstrapContext context) {
        context.getLifecycleManager().registerEventHandler(LifecycleEvents.DATAPACK_DISCOVERY, event -> {
            try {
                final var packUrl = AtlasBootstrap.class.getResource(PACK_PATH);
                if (packUrl == null) {
                    throw new IllegalStateException("Bundled AlpineAtlas worldgen pack is missing");
                }
                final var discovered = event.registrar().discoverPack(
                        packUrl.toURI(),
                        "worldgen",
                        configurer -> configurer.position(false, Datapack.Position.TOP)
                );
                if (discovered == null) {
                    throw new IllegalStateException("Paper could not load the bundled AlpineAtlas worldgen pack");
                }
            } catch (final URISyntaxException | IOException exception) {
                throw new IllegalStateException("Could not register the bundled AlpineAtlas worldgen pack", exception);
            }
        });
    }
}
