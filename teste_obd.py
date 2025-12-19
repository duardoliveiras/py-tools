import time
import obd

PORT = "/dev/tty.usbserial-120"
BAUD = 38400

MIN_KMH = 0.5
MAX_KMH = 160.0
MAX_DT = 0.5
PRINT_EVERY_S = 0.5


def main():
    conn = obd.OBD(PORT, baudrate=BAUD, fast=False)
    cmd = obd.commands.SPEED

    start = time.monotonic()
    last_t = start
    last_print = start

    dist_m = 0.0

    moving_time_s = 0.0
    speed_time_sum = 0.0

    samples = 0
    valid = 0

    print("Monitor OBD iniciado. Ctrl+C para parar.\n")

    try:
        while True:
            now = time.monotonic()
            dt = now - last_t
            last_t = now
            samples += 1

            if dt <= 0 or dt > MAX_DT:
                continue

            r = conn.query(cmd)
            if r.is_null():
                continue

            v_kmh = r.value.to("km/h").magnitude

            if v_kmh < 0 or v_kmh > MAX_KMH:
                continue

            valid += 1

            # só acumula quando está realmente em movimento
            if v_kmh >= MIN_KMH:
                v_mps = v_kmh / 3.6
                dist_m += v_mps * dt

                moving_time_s += dt
                speed_time_sum += v_kmh * dt

            if now - last_print >= PRINT_EVERY_S:
                elapsed = now - start
                avg_kmh = (speed_time_sum /
                           moving_time_s) if moving_time_s > 0 else 0.0
                dist_km = dist_m / 1000.0

                hz = valid / elapsed if elapsed > 0 else 0.0

                print(
                    f"t={elapsed:6.1f}s | v={v_kmh:5.1f} km/h | "
                    f"v̄(mov)={avg_kmh:5.1f} km/h | dist={dist_m:8.1f} m ({dist_km:6.3f} km) | "
                    f"Hz~{hz:5.1f}"
                )
                last_print = now

    except KeyboardInterrupt:
        end = time.monotonic()
        elapsed = end - start
        avg_kmh = (speed_time_sum /
                   moving_time_s) if moving_time_s > 0 else 0.0

        print("\n--- RESUMO ---")
        print(f"Tempo total:         {elapsed:.1f} s")
        print(f"Tempo em movimento:  {moving_time_s:.1f} s")
        print(f"Distância:           {dist_m:.1f} m  ({dist_m/1000.0:.3f} km)")
        print(f"Velocidade média (mov): {avg_kmh:.2f} km/h")
        print(f"Amostras:            {samples}")
        print(f"Amostras válidas:    {valid}")
        if elapsed > 0:
            print(f"Hz médio (válidas):  {valid/elapsed:.2f}")


if __name__ == "__main__":
    main()
