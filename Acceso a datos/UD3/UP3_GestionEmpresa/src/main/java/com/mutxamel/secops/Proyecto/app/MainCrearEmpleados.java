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

            Empleado emp1 = new Empleado("Ana", "ana@empresa.example",
                    new BigDecimal("1800.00"), LocalDate.of(2024, 3, 1));
            em.persist(emp1);

            Empleado emp2 = new Empleado("Luis", "luis@empresa.example",
                    new BigDecimal("2100.00"), LocalDate.of(2023, 9, 15));
            em.persist(emp2);

            Empleado emp3 = new Empleado("Marta", "marta@empresa.example",
                    new BigDecimal("1950.00"), LocalDate.of(2025, 1, 20));
            em.persist(emp3);

            tx.commit();
            System.out.printf("Creados: %s | %s | %s%n", emp1, emp2, emp3);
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
