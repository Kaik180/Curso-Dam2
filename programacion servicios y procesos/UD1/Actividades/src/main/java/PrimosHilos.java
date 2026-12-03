import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Scanner;

class RegistroPrimos {
    private final List<Integer> primos = new ArrayList<>();

    public synchronized void agregar(int primo) {
        primos.add(primo);
    }

    public synchronized int getTotal() {
        return primos.size();
    }

    public synchronized List<Integer> getPrimosOrdenados() {
        List<Integer> copia = new ArrayList<>(primos);
        Collections.sort(copia);
        return copia;
    }
}

class BuscadorPrimos extends Thread {
    private final int inicio;
    private final int fin;
    private final RegistroPrimos registro;
    private int cantidadPrimos;

    public BuscadorPrimos(int inicio, int fin, RegistroPrimos registro) {
        this.inicio = inicio;
        this.fin = fin;
        this.registro = registro;
        this.cantidadPrimos = 0;
    }

    private boolean esPrimo(int numero) {
        if (numero <= 1) {
            return false;
        }
        if (numero == 2) {
            return true;
        }
        if (numero % 2 == 0) {
            return false;
        }
        for (int i = 3; i * i <= numero; i += 2) {
            if (numero % i == 0) {
                return false;
            }
        }
        return true;
    }

    @Override
    public void run() {
        for (int i = inicio; i <= fin; i++) {
            if (esPrimo(i)) {
                cantidadPrimos++;
                registro.agregar(i);
            }
        }
        System.out.println("Hilo [" + getName() + "] calculó " + cantidadPrimos
                + " primos en el rango [" + inicio + " - " + fin + "]");
    }

    public int getCantidadPrimos() {
        return cantidadPrimos;
    }
}

public class PrimosHilos {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);

        System.out.print("Introduce el número máximo (N): ");
        int n = scanner.nextInt();

        System.out.print("Introduce el número de hilos: ");
        int numHilos = scanner.nextInt();

        RegistroPrimos registro = new RegistroPrimos();
        BuscadorPrimos[] hilos = new BuscadorPrimos[numHilos];
        int rango = n / numHilos;

        long tiempoInicio = System.currentTimeMillis();

        for (int i = 0; i < numHilos; i++) {
            int inicio = i * rango + 1;
            int fin = (i == numHilos - 1) ? n : (i + 1) * rango;

            hilos[i] = new BuscadorPrimos(inicio, fin, registro);
            hilos[i].start();
        }

        int totalPrimos = 0;
        for (int i = 0; i < numHilos; i++) {
            try {
                hilos[i].join();
                totalPrimos += hilos[i].getCantidadPrimos();
            } catch (InterruptedException e) {
                System.err.println("El hilo fue interrumpido: " + e.getMessage());
            }
        }

        long tiempoFin = System.currentTimeMillis();
        long tiempoTotal = tiempoFin - tiempoInicio;

        System.out.println("\nTotal de primos encontrados: " + totalPrimos);
        System.out.println("Primos guardados en el registro compartido: " + registro.getTotal());
        if (registro.getTotal() != totalPrimos) {
            System.err.println("ERROR: el registro compartido no coincide con la suma de los hilos");
        }
        if (n <= 200) {
            System.out.println("Primos: " + registro.getPrimosOrdenados());
        }
        System.out.println("Tiempo total: " + tiempoTotal + " ms");

        scanner.close();
    }
}
