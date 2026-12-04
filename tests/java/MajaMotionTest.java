import ru.aiforge.riftworld.world.MajaMotion;
public final class MajaMotionTest {
    private static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    public static void main(String[] args) {
        if (MajaMotion.breach(0) != 0 || MajaMotion.breach(MajaMotion.BREACH_TICKS) != 0) throw new AssertionError("cycle boundary");
        if (MajaMotion.targetY(62, 220) < 77.9) throw new AssertionError("breach apex");
        // v0.58.0: окно «хвоста из воды» не пересекается с выпрыгиванием.
        check(MajaMotion.tailBreach(220) == 0.0, "tail overlaps breach");
        check(Math.abs(MajaMotion.tailBreach(1600) - 1.0) < 0.0001, "tail apex phase");
        check(MajaMotion.breach(1600) == 0.0, "breach overlaps tail");
        // Блуждание глубины: ноль на пике выпрыгивания и в противофазе.
        check(Math.abs(MajaMotion.depthWander(220)) < 0.0001, "wander zero at breach apex");
        check(Math.abs(MajaMotion.depthWander(1420)) < 0.0001, "wander zero opposite");
        double y = 30, low = y, high = y, tailHigh = 0;
        for (int t = 0; t <= MajaMotion.PERIOD; t++) {
            double v = MajaMotion.verticalSpeed(y, MajaMotion.targetY(62, t));
            if (Math.abs(v) > .320001) throw new AssertionError("unbounded vertical motion");
            y += v; low = Math.min(low, y); high = Math.max(high, y);
            if (t >= MajaMotion.TAIL_START && t <= MajaMotion.TAIL_START + MajaMotion.TAIL_TICKS) {
                tailHigh = Math.max(tailHigh, y);
            }
        }
        if (high < 75) throw new AssertionError("breach peak failed: " + high);
        // v0.58.0: период заканчивается не на 30, а на цели расписания
        // (глубина гуляет), зверь ныряет ниже и встаёт хвостом вверх.
        double endTarget = MajaMotion.targetY(62, MajaMotion.PERIOD);
        if (Math.abs(y - endTarget) > 0.5) throw new AssertionError("return failed: y=" + y + " target=" + endTarget);
        if (low > 27.0) throw new AssertionError("no dive: low=" + low);
        if (tailHigh < 50.0) throw new AssertionError("no tail stand: tailHigh=" + tailHigh);
        if (Math.abs(MajaMotion.breach(-1)) > .0001) throw new AssertionError("negative phase");
        System.out.println("OK: breach rises, dives, stands its tail and returns; peak=" + high + " low=" + low + " tail=" + tailHigh);
    }
}
