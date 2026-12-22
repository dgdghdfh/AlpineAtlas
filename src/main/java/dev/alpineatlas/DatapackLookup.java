package dev.alpineatlas;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.GZIPInputStream;

/** Reads the per-world enabled datapack list from level.dat without depending on server internals. */
final class DatapackLookup {
    private DatapackLookup() {}

    /**
     * Returns the pack identifiers in {@code Data.DataPacks.Enabled}, or {@code null} when the
     * file does not look like a compressed level file.
     */
    static List<String> enabledPacks(final Path levelDat) throws IOException {
        try (InputStream raw = Files.newInputStream(levelDat);
             DataInputStream in = new DataInputStream(new GZIPInputStream(raw))) {
            int rootType = in.readUnsignedByte();
            if (rootType != 10) return null;
            in.readUTF(); // root compound name, normally empty
            List<String> enabled = new ArrayList<>();
            readCompound(in, enabled);
            return enabled;
        }
    }

    private static void readCompound(final DataInputStream in, final List<String> enabled) throws IOException {
        while (true) {
            int type = in.readUnsignedByte();
            if (type == 0) return;
            String name = in.readUTF();
            if (type == 10 && (name.equals("Data") || name.equals("DataPacks"))) {
                readCompound(in, enabled);
            } else if (type == 9 && name.equals("Enabled")) {
                int elementType = in.readUnsignedByte();
                int length = in.readInt();
                for (int i = 0; i < length; i++) {
                    if (elementType == 8) enabled.add(in.readUTF());
                    else skipPayload(in, elementType);
                }
            } else {
                skipPayload(in, type);
            }
        }
    }

    private static void skipPayload(final DataInputStream in, final int type) throws IOException {
        switch (type) {
            case 1 -> in.readByte();
            case 2 -> in.readShort();
            case 3 -> in.readInt();
            case 4 -> in.readLong();
            case 5 -> in.readFloat();
            case 6 -> in.readDouble();
            case 7 -> in.skipNBytes(in.readInt());
            case 8 -> in.readUTF();
            case 9 -> {
                int elementType = in.readUnsignedByte();
                int length = in.readInt();
                for (int i = 0; i < length; i++) skipPayload(in, elementType);
            }
            case 10 -> {
                while (true) {
                    int childType = in.readUnsignedByte();
                    if (childType == 0) break;
                    in.readUTF();
                    skipPayload(in, childType);
                }
            }
            case 11 -> in.skipNBytes(4L * in.readInt());
            case 12 -> in.skipNBytes(8L * in.readInt());
            default -> throw new IOException("Unknown NBT tag type " + type);
        }
    }
}
