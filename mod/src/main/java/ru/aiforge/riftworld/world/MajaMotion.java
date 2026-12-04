package ru.aiforge.riftworld.world;

/**
 * Pure, bounded movement schedule; geometry still uses the full collision envelopes.
 *
 * <p>v0.58.0 — зверь стал живее, расписание пополнилось двумя событиями:</p>
 * <ul>
 *   <li><b>Глубина гуляет</b> ({@link #depthWander(int)}): крейсерская глубина
 *       медленно ходит вверх-вниз на ±6 блоков — Майя то поднимается ближе
 *       к свету, то уходит вглубь. Ноль блуждания совпадает с пиком
 *       выпрыгивания (тик 220), чтобы проверенные пробы глубины не сбивались.</li>
 *   <li><b>Хвост из воды</b> ({@link #tailBreach(int)}): раз в период зверь
 *       встаёт хвостом вверх — голова подходит к самой поверхности, а хвост
 *       поднимается над водой. Окно [1400, 1800] не пересекается ни с
 *       выпрыгиванием [0, 440], ни с окном пробы глубины (~600–1050).</li>
 * </ul>
 */
public final class MajaMotion {
    public static final int PERIOD = 2400;
    public static final int BREACH_TICKS = 440;
    /** Окно «хвоста из воды»: начало, конец и пик (синус 0..1..0). */
    public static final int TAIL_START = 1400;
    public static final int TAIL_TICKS = 400;
    /** Размах гуляния глубины, блоков вверх-вниз от крейсерских −32. */
    public static final double WANDER_AMP = 6.0;
    /** Подъём головы при «хвосте из воды»: голова подходит к поверхности. */
    public static final double TAIL_LIFT = 34.0;
    private MajaMotion() {}
    public static double breach(int tick) {
        int t = Math.floorMod(tick, PERIOD);
        return t < BREACH_TICKS ? Math.sin(Math.PI * t / BREACH_TICKS) : 0.0;
    }
    /**
     * «Хвост из воды»: 0 вне окна, синус 0..1..0 внутри.
     * Пик — тик 1600: голова у поверхности, хвост поднят над водой.
     */
    public static double tailBreach(int tick) {
        int t = Math.floorMod(tick, PERIOD) - TAIL_START;
        return t >= 0 && t < TAIL_TICKS ? Math.sin(Math.PI * t / TAIL_TICKS) : 0.0;
    }
    /**
     * Медленное гуляние крейсерской глубины: ±6 блоков за период.
     * Ноль — на пике выпрыгивания (тик 220), чтобы подъём головы
     * остался ровно таким, каким его проверяют старые пробы.
     */
    public static double depthWander(int tick) {
        int t = Math.floorMod(tick, PERIOD);
        return WANDER_AMP * Math.sin(2.0 * Math.PI * (t - 220) / PERIOD);
    }
    public static double targetY(int sea, int tick) {
        return sea - 32.0 + 48.0 * breach(tick) + TAIL_LIFT * tailBreach(tick) + depthWander(tick);
    }
    public static double verticalSpeed(double y, double target) {
        return Math.max(-0.32, Math.min(0.32, (target - y) * 0.055));
    }
}
