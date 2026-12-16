import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

public class MonitorStock {
    public static void main(String[] args) throws InterruptedException {
        ScheduledExecutorService scheduler = Executors.newScheduledThreadPool(2);
        DateTimeFormatter formato = DateTimeFormatter.ofPattern("HH:mm:ss");

        // Tarea 1: Limpieza de Carritos (una sola vez, a los 5 segundos)
        scheduler.schedule(
                () -> System.out.println("Limpiando carritos abandonados..."),
                5, TimeUnit.SECONDS);

        // Tarea 2: Reabastecimiento (cada 3 segundos, contados desde el inicio de cada ejecución)
        scheduler.scheduleAtFixedRate(
                () -> System.out.println("Revisando inventario - Hora: " + LocalTime.now().format(formato)),
                0, 3, TimeUnit.SECONDS);

        // Tarea 3: Copia de Seguridad (4 segundos entre el final de una y el inicio de la siguiente)
        scheduler.scheduleWithFixedDelay(() -> {
            try {
                TimeUnit.SECONDS.sleep(1);
                System.out.println("Haciendo Backup... Terminado.");
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, 0, 4, TimeUnit.SECONDS);

        // Cierre ordenado a los 18 segundos
        TimeUnit.SECONDS.sleep(18);
        scheduler.shutdown();
        try {
            if (!scheduler.awaitTermination(5, TimeUnit.SECONDS)) {
                scheduler.shutdownNow();
            }
        } catch (InterruptedException e) {
            scheduler.shutdownNow();
            Thread.currentThread().interrupt();
        }
        System.out.println("Monitor de stocks cerrado.");
    }
}
