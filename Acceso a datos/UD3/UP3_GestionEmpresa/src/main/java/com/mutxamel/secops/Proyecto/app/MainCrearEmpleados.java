package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Empleado;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

import java.math.BigDecimal;
import java.time.LocalDate;

public class MainCrearEmpleados {

    public static void main(String[] args) {
        EntityManager em = GestionPersistencia.crearEntityManager();
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            Empleado ana = new Empleado("Ana", "ana@empresa.example",
                    new BigDecimal("1800.00"), LocalDate.of(2024, 3, 1));
            em.persist(ana);

            Empleado luis = new Empleado("Luis", "luis@empresa.example",
                    new BigDecimal("2100.00"), LocalDate.of(2023, 9, 15));
            em.persist(luis);

            Empleado marta = new Empleado("Marta", "marta@empresa.example",
                    new BigDecimal("1950.00"), LocalDate.of(2025, 1, 20));
            em.persist(marta);

            tx.commit();
            System.out.printf("Creados:%n  %s%n  %s%n  %s%n", ana, luis, marta);
        } catch (Exception e) {
            if (tx != null && tx.isActive()) {
                tx.rollback();
                System.out.println("Rollback: no se ha guardado ningún empleado.");
            }
            e.printStackTrace();
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
