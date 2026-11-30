package ru.aiforge.riftworld.world;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import javax.annotation.Nullable;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

import ru.aiforge.riftworld.RiftWorld;

/**
 * v0.49.0 — «Закон Элисара»: розыск и предупреждения.
 *
 * <p>Правило простое и читаемое:</p>
 * <ul>
 *   <li>Удар по стражу или жителю — предупреждение. Страж отвечает
 *       предупредительным криком, но <b>не убивает</b>: он лишь отступает и
 *       зовёт подкрепление.</li>
 *   <li>Если смерть жителя или стража видел кто-то из стражей или горожан —
 *       убийца получает <b>розыск</b>: стражей переводят в погоню.</li>
 * </ul>
 *
 * <p>v0.57.0: тюрьма, камера, конфискация вещей и склад при аресте удалены
 * полностью. Розыск остался: за убийство, увиденное городом, игрока ищут
 * стражи, но после смерти он просто возрождается как обычно — без клетки,
 * без склада и без потери вещей.</p>
 *
 * <p>Состояние хранится в мире, поэтому розыск переживает перезапуск.</p>
 */
public final class ElisarLaw extends net.minecraft.world.level.saveddata.SavedData {

    public static final String ID = RiftWorld.MODID + "_law";

    /** Состояние розыска одного игрока. */
    public static final class Wanted {
        /** Сколько горожан видели убийство. */
        public int witnesses;
        /** Метка времени начала розыска (game time). */
        public long since;
        /** Предупреждений за последнее время — до трёх предупреждений. */
        public int warnings;
        /** Срок розыска в тиках (5 минут). */
        public long expiresAt;

        public boolean active(long now) {
            return now < expiresAt;
        }
    }

    private final Map<UUID, Wanted> wanted = new HashMap<>();

    /** Имя файла сохранения в мире. */
    private static final String DATA_NAME = RiftWorld.MODID + "_law";

    /**
     * Закон города живёт в данных мира: розыск должен пережить перезапуск
     * сервера, иначе игрок может обойти наказание, просто перезайдя в игру.
     */
    public static ElisarLaw get(ServerLevel level) {
        return level.getServer().overworld().getDataStorage().computeIfAbsent(
                ElisarLaw::load, ElisarLaw::new, DATA_NAME);
    }

    // ------------------------------------------------------------------
    // Розыск
    // ------------------------------------------------------------------

    /** Сообщить о преступлении: зафиксировать убийцу и начать розыск. */
    public void reportCrime(ServerLevel level, ServerPlayer criminal, int witnessCount) {
        Wanted w = wanted.computeIfAbsent(criminal.getUUID(), k -> new Wanted());
        w.witnesses += Math.max(1, witnessCount);
        w.since = level.getGameTime();
        w.expiresAt = level.getGameTime() + 5L * 60L * 20L;
        setDirty();
    }

    /** Розыск активен? */
    public boolean isWanted(ServerLevel level, ServerPlayer player) {
        Wanted w = wanted.get(player.getUUID());
        if (w == null) {
            return false;
        }
        if (!w.active(level.getGameTime())) {
            wanted.remove(player.getUUID());
            setDirty();
            return false;
        }
        return true;
    }

    /** Заметки розыска игрока (для UI/сообщений). */
    @Nullable
    public Wanted wanted(ServerPlayer player) {
        return wanted.get(player.getUUID());
    }

    /** Снять розыск. */
    public void clear(ServerPlayer player) {
        if (wanted.remove(player.getUUID()) != null) {
            setDirty();
        }
    }

    /** Выдать предупреждение. Возвращает номер предупреждения. */
    public int warn(ServerPlayer player) {
        Wanted w = wanted.computeIfAbsent(player.getUUID(), k -> new Wanted());
        w.warnings++;
        setDirty();
        return w.warnings;
    }

    public int warnings(ServerPlayer player) {
        Wanted w = wanted.get(player.getUUID());
        return w == null ? 0 : w.warnings;
    }

    // ------------------------------------------------------------------
    // Сохранение
    // ------------------------------------------------------------------

    @Override
    public CompoundTag save(CompoundTag tag) {
        net.minecraft.nbt.ListTag list = new net.minecraft.nbt.ListTag();
        for (Map.Entry<UUID, Wanted> e : wanted.entrySet()) {
            CompoundTag t = new CompoundTag();
            t.putUUID("id", e.getKey());
            t.putInt("witnesses", e.getValue().witnesses);
            t.putLong("since", e.getValue().since);
            t.putInt("warnings", e.getValue().warnings);
            t.putLong("expiresAt", e.getValue().expiresAt);
            list.add(t);
        }
        tag.put("wanted", list);
        // v0.57.0: списки «confiscated» и «jails» больше не пишутся — тюрьмы
        // и конфискации больше нет. Старые данные в мире просто игнорируются.
        return tag;
    }

    public static ElisarLaw load(CompoundTag tag) {
        ElisarLaw law = new ElisarLaw();
        law.readFrom(tag);
        return law;
    }

    private void readFrom(CompoundTag tag) {
        wanted.clear();
        net.minecraft.nbt.ListTag list = tag.getList("wanted", 10);
        for (int i = 0; i < list.size(); i++) {
            CompoundTag t = list.getCompound(i);
            Wanted w = new Wanted();
            w.witnesses = t.getInt("witnesses");
            w.since = t.getLong("since");
            w.warnings = t.getInt("warnings");
            w.expiresAt = t.getLong("expiresAt");
            wanted.put(t.getUUID("id"), w);
        }
    }
}
