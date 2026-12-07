package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Departamento;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;
import jakarta.persistence.EntityTransaction;

public class MainModificarDepartamento {

    public static void main(String[] args) {
        if (args.length != 2 || args[1].isBlank()) {
            System.out.println("ERROR: indicar identificador y nuevo nombre (entre comillas si lleva espacios).");
            return;
        }

        long idDepto;
        try {
            idDepto = Long.parseLong(args[0]);
        } catch (NumberFormatException ex) {
            System.out.printf("Identificador incorrecto: %s%n", args[0]);
            return;
        }
        String nuevoNombre = args[1].trim();

        EntityManager em = GestionPersistencia.crearEntityManager();
        EntityTransaction tx = null;
        try {
            tx = em.getTransaction();
            tx.begin();

            Departamento depto = em.find(Departamento.class, idDepto);
            if (depto != null) {
                depto.setNombre(nuevoNombre); // dirty checking: el UPDATE se lanza en el commit
            }

            tx.commit();
            System.out.println(depto != null ? "Modificado: " + depto : "No existe el departamento.");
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
