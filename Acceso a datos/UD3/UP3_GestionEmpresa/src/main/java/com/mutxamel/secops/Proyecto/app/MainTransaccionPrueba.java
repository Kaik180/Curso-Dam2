package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

/** Sesión 1: transferencia de 100 € de Ana a Luis. Con el argumento "fallo" fuerza el rollback. */
public class MainTransaccionPrueba {

    public static void main(String[] args) {
        boolean simularFallo = args.length > 0 && args[0].equalsIgnoreCase("fallo");

        EntityManager em = GestionPersistencia.crearEntityManager();
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            actualizar(em, "UPDATE cuentas_prueba SET saldo = saldo - 100 WHERE titular = 'Ana'");

            if (simularFallo) {
                throw new RuntimeException("Fallo de red simulado");
            }

            actualizar(em, "UPDATE cuentas_prueba SET saldo = saldo + 100 WHERE titular = 'Luis'");

            tx.commit();
            System.out.println("Transferencia confirmada (commit).");
        } catch (Exception e) {
            if (tx != null && tx.isActive()) {
                tx.rollback();
                System.out.println("Transferencia cancelada (rollback).");
            }
            e.printStackTrace();
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }

    private static void actualizar(EntityManager em, String sql) {
        if (em.createNativeQuery(sql).executeUpdate() != 1) {
            throw new IllegalStateException("Falta la cuenta: ejecuta antes 02_cuentas_prueba.sql");
        }
    }
}
