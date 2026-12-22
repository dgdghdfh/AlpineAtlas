package dev.alpineatlas;

import org.bukkit.Bukkit;
import org.bukkit.block.data.BlockData;
import org.bukkit.generator.LimitedRegion;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;

/**
 * Block-by-block blueprints exported from the Blender design files
 * (AlpineAtlas-Blender/blueprints) and packed into the jar resource
 * {@code /blueprints.bin} by scripts/export_java_blueprints.py.
 *
 * <p>Each design's y=0 layer is its apron and floor level; blocks with negative y hang below
 * it as a stone plinth so a building set on a slope has a stepped base that reaches into the
 * hillside. All blocks fit inside |x| &lt;= radiusX, |z| &lt;= radiusZ.</p>
 *
 * <p>Entrance cells listed in {@code stepX}/{@code stepZ} are the stair run leading up to the
 * doorway. The stored stair block there is only a flat-terrain fallback: the populator drops
 * it and seats one stair on the real terrain surface of that column instead.</p>
 */
final class Blueprints {
    /** Kind 0..23, matching RegionalStructurePopulator.FORMS. */
    static final int KINDS = 24;
    private static final int MAGIC = 0x41414250; // "AABP"
    private static final int VERSION = 2;

    private static final String[] PALETTE;
    private static final Design[] DESIGNS;

    static {
        try (InputStream raw = Blueprints.class.getResourceAsStream("/blueprints.bin")) {
            if (raw == null) throw new IllegalStateException("blueprints.bin is missing from the plugin jar");
            try (DataInputStream in = new DataInputStream(new BufferedInputStream(raw))) {
                if (in.readInt() != MAGIC || in.readInt() != VERSION) {
                    throw new IllegalStateException("Unsupported blueprints.bin");
                }
                final int paletteSize = in.readInt();
                PALETTE = new String[paletteSize];
                for (int i = 0; i < paletteSize; i++) PALETTE[i] = in.readUTF();
                final int count = in.readInt();
                DESIGNS = new Design[count];
                for (int i = 0; i < count; i++) {
                    final int kind = in.readInt();
                    final int rx = in.readInt();
                    final int rz = in.readInt();
                    final int n = in.readInt();
                    final int stepCount = in.readInt();
                    final short[] x = new short[n], y = new short[n], z = new short[n], state = new short[n];
                    for (int j = 0; j < n; j++) {
                        x[j] = in.readShort();
                        y[j] = in.readShort();
                        z[j] = in.readShort();
                        state[j] = in.readShort();
                    }
                    final short[] stepX = new short[stepCount], stepZ = new short[stepCount];
                    for (int j = 0; j < stepCount; j++) {
                        stepX[j] = in.readShort();
                        stepZ[j] = in.readShort();
                    }
                    DESIGNS[i] = new Design(kind, rx, rz, x, y, z, state, stepX, stepZ);
                }
            }
        } catch (IOException e) {
            throw new ExceptionInInitializerError(e);
        }
        if (DESIGNS.length != KINDS) {
            throw new IllegalStateException("Expected " + KINDS + " blueprints, found " + DESIGNS.length);
        }
    }

    private Blueprints() {
    }

    static Design design(final int kind) {
        return DESIGNS[kind];
    }

    private static volatile BlockData[] data;

    private static BlockData[] data() {
        BlockData[] local = data;
        if (local == null) {
            synchronized (Blueprints.class) {
                local = data;
                if (local == null) {
                    local = new BlockData[PALETTE.length];
                    for (int i = 0; i < local.length; i++) {
                        try {
                            local[i] = Bukkit.createBlockData(PALETTE[i]);
                        } catch (IllegalArgumentException e) {
                            throw new IllegalStateException("Invalid blueprint block state: " + PALETTE[i], e);
                        }
                    }
                    data = local;
                }
            }
        }
        return local;
    }

    /** Block state of block {@code index} of {@code design}. */
    static BlockData block(final Design design, final int index) {
        return data()[design.state()[index]];
    }

    record Design(int kind, int radiusX, int radiusZ,
                  short[] x, short[] y, short[] z, short[] state,
                  short[] stepX, short[] stepZ) {
    }
}
