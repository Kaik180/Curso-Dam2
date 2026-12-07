package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Empleado;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;

public class MainRecuperarEmpleado {

    public static void main(String[] args) {
        if (args.length < 1) {
            System.out.println("ERROR: indicar identificador del empleado.");
            return;
        }
        long idEmpleado;
        try {
            idEmpleado = Long.parseLong(args[0]);
        } catch (NumberFormatException ex) {
            System.out.printf("Identificador incorrecto: %s%n", args[0]);
            return;
        }
        EntityManager em = GestionPersistencia.crearEntityManager();
        try {
            Empleado empleado = em.find(Empleado.class, idEmpleado);
            if (empleado != null) {
                System.out.printf("Empleado con id %d: %s%n", idEmpleado, empleado);
            } else {
                System.out.printf("No existe empleado con id %d.%n", idEmpleado);
            }
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
