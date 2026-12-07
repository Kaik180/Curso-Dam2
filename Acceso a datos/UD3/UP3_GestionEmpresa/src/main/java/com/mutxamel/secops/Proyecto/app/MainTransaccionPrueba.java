package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

public class MainTransaccionPrueba {

    public static void main(String[] args) {
        EntityManager em = GestionPersistencia.crearEntityManager();
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            em.createNativeQuery("UPDATE cuentas_prueba SET saldo = saldo - 100 WHERE titular = 'Ana'")
                    .executeUpdate();

            // Prueba de fallo y rollback: descomentar la línea siguiente
            // if (true) throw new RuntimeException("Fallo de red simulado");

            em.createNativeQuery("UPDATE cuentas_prueba SET saldo = saldo + 100 WHERE titular = 'Luis'")
                    .executeUpdate();

            tx.commit();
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
