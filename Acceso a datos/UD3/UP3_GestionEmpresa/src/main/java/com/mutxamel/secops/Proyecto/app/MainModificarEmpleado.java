package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Empleado;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

import java.math.BigDecimal;

public class MainModificarEmpleado {

    public static void main(String[] args) {
        if (args.length != 2) {
            System.out.println("ERROR: indicar identificador y nuevo salario (ej: 2 2300.00).");
            return;
        }

        long idEmpleado;
        BigDecimal nuevoSalario;
        try {
            idEmpleado = Long.parseLong(args[0]);
            nuevoSalario = new BigDecimal(args[1]);
        } catch (NumberFormatException ex) {
            System.out.printf("Argumentos incorrectos: %s %s%n", args[0], args[1]);
            return;
        }
        if (nuevoSalario.signum() < 0) {
            System.out.println("ERROR: el salario no puede ser negativo.");
            return;
        }

        EntityManager em = GestionPersistencia.crearEntityManager();
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            Empleado empleado = em.find(Empleado.class, idEmpleado);
            if (empleado != null) {
                empleado.setSalario(nuevoSalario);
            }

            tx.commit();
            System.out.println(empleado != null ? "Modificado: " + empleado : "No existe el empleado.");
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
