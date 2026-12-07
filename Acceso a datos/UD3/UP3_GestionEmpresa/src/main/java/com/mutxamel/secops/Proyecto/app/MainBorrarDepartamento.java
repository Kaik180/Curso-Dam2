package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Departamento;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

public class MainBorrarDepartamento {

    public static void main(String[] args) {
        if (args.length != 1) {
            System.out.println("ERROR: indicar identificador del departamento.");
            return;
        }

        long idDepto;
        try {
            idDepto = Long.parseLong(args[0]);
        } catch (NumberFormatException ex) {
            System.out.printf("Identificador incorrecto: %s%n", args[0]);
            return;
        }

        EntityManager em = GestionPersistencia.crearEntityManager();
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            Departamento depto = em.find(Departamento.class, idDepto);
            if (depto != null) {
                em.remove(depto);
            }

            tx.commit();
            System.out.println(depto != null ? "Borrado: " + depto : "No existe el departamento.");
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
