package dev.alpineatlas;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.logging.Logger;

/**
 * Persistent history of generated buildings, oldest entries first. The limit is a memory guard;
 * with the default it is far above what a single world normally contains. Only the owning
 * plugin's save task accesses the file system.
 */
final class BuildingIndex {
    private static final int MIN_LIMIT = 1024;
    private final int limit;
    private final LinkedHashMap<Long, Entry> entries = new LinkedHashMap<>();
    private final Path file;
    private final Logger logger;
    private final Object writer = new Object();
    private boolean dirty;

    record Entry(int x, int y, int z, int chestY, String name) {
        long key() {
            return ((long)(x >> 4) << 32) ^ ((z >> 4) & 0xffffffffL);
        }
        double distanceSquared(int sx, int sz) {
            double dx = x - sx, dz = z - sz;
            return dx * dx + dz * dz;
        }
    }

    BuildingIndex(Path file, Logger logger, int limit) {
        this.file = file;
        this.logger = logger;
        this.limit = Math.max(MIN_LIMIT, limit);
        if (!Files.isRegularFile(file)) return;
        try (BufferedReader reader = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
            String line;
            while ((line = reader.readLine()) != null) {
                String[] fields = line.split("\\t", 5);
                if (fields.length != 5) continue;
                try {
                    Entry entry = new Entry(Integer.parseInt(fields[0]), Integer.parseInt(fields[1]),
                            Integer.parseInt(fields[2]), Integer.parseInt(fields[3]), fields[4]);
                    entries.put(entry.key(), entry);
                } catch (NumberFormatException ignored) {
                    // Keep the rest of the file usable if one line was damaged.
                }
            }
            while (entries.size() > this.limit) {
                entries.pollFirstEntry();
                dirty = true;
            }
        } catch (IOException ex) {
            logger.warning("无法读取建筑记录 " + ex.getMessage());
        }
    }

    synchronized void record(Entry entry) {
        entries.put(entry.key(), entry);
        while (entries.size() > limit) entries.pollFirstEntry();
        dirty = true;
    }

    synchronized int size() {
        return entries.size();
    }

    synchronized Entry nearest(int x, int z) {
        double best = Double.MAX_VALUE;
        Entry result = null;
        for (Entry e : entries.values()) {
            double distance = e.distanceSquared(x, z);
            if (distance < best) {
                best = distance;
                result = e;
            }
        }
        return result;
    }

    void flush() {
        synchronized (writer) {
            List<Entry> snapshot;
            synchronized (this) {
                if (!dirty) return;
                snapshot = new ArrayList<>(entries.values());
                dirty = false;
            }
            Path temp = file.resolveSibling(file.getFileName() + ".tmp");
            try {
                Files.createDirectories(file.getParent());
                try (BufferedWriter out = Files.newBufferedWriter(temp, StandardCharsets.UTF_8)) {
                    for (Entry e : snapshot) {
                        out.write(e.x + "\t" + e.y + "\t" + e.z + "\t" + e.chestY + "\t" + e.name);
                        out.newLine();
                    }
                }
                Files.move(temp, file, StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException ex) {
                synchronized (this) { dirty = true; }
                logger.warning("无法保存建筑记录 " + ex.getMessage());
            }
        }
    }
}
