package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Empleado;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

public class MainBorrarEmpleado {

    public static void main(String[] args) {
        if (args.length != 1) {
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
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            Empleado empleado = em.find(Empleado.class, idEmpleado);
            if (empleado != null) {
                em.remove(empleado);
            }

            tx.commit();
            System.out.println(empleado != null ? "Borrado: " + empleado : "No existe el empleado.");
        } catch (Exception e) {
            if (tx != null && tx.isActive()) {
                tx.rollback();
            }
            e.printStackTrace();
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
