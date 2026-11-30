package ru.aiforge.riftworld.world;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import ru.aiforge.riftworld.RiftWorld;

/**
 * v0.49.0 — «городской закон» Элисара: арест и розыск.
 *
 * <p>Цепочка, как её просил игрок:</p>
 * <ol>
 *   <li>Убил стража (или жителя) <b>на глазах у города</b> — преступление
 *       зафиксировано ({@link ElisarWitness}), игрок попадает в розыск.</li>
 *   <li>Стражи переходят в погоню за разыскиваемым ({@link ElisarGuardEntity}).</li>
 * </ol>
 *
 * <p>v0.57.0: тюрьма удалена полностью. После смерти разыскиваемого больше
 * <b>не сажают в камеру</b>, вещи <b>не конфискуются</b>, склад при тюрьме
 * <b>не создаётся</b>. Игрок просто возрождается как обычно — розыск при
 * этом остаётся в силе (он и так живёт в данных мира и переживает смерть).</p>
 */
@Mod.EventBusSubscriber(modid = RiftWorld.MODID)
public final class ElisarLawEvents {

    private ElisarLawEvents() {
    }

    /**
     * Игрок умер и попал на respawn.
     *
     * <p>Розыск живёт в данных мира ({@link ElisarLaw} — SavedData), поэтому
     * переносить его на клона НЕ нужно: он и так остаётся в силе. Клон того
     * же игрока имеет тот же UUID, а состояние закона и так хранится по
     * UUID. Копировать розыск заново значило бы обнулять его срок.</p>
     */
    @SubscribeEvent
    public static void onPlayerClone(PlayerEvent.Clone event) {
        // Розыск переживает смерть сам: см. ElisarLaw (SavedData).
    }

    /**
     * Смерть игрока.
     *
     * <p>v0.57.0: тюрьмы и конфискации больше нет. Обработчик оставляет только
     * диагностический след в чат: видно, что событие пришло и что в момент
     * смерти розыск был активен. Никаких посадок, клеток и складов.</p>
     */
    @SubscribeEvent
    public static void onLivingDeath(LivingDeathEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        ServerLevel level = (ServerLevel) player.level();
        ElisarLaw law = ElisarLaw.get(level);
        // Отпечаток в чат: видно, что обработчик вообще вызвался и что он
        // думает о розыске. Раньше падение выглядело как «ничего не случилось».
        player.displayClientMessage(Component.literal(
                "§9[закон] смерть игрока, розыск активен: "
                        + law.isWanted(level, player)
                        + ", gameTime=" + level.getGameTime()
                        + ", dim=" + level.dimension().location().getPath()), true);
        // Розыск НЕ снимаем: он истечёт сам по своему сроку (5 минут).
    }
}
