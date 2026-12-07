package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Departamento;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;

import java.util.List;

public class MainListarDepartamentos {

    public static void main(String[] args) {
        EntityManager em = GestionPersistencia.crearEntityManager();
        try {
            List<Departamento> departamentos = em.createQuery(
                    "SELECT d FROM Departamento d", Departamento.class
            ).getResultList();

            if (departamentos.isEmpty()) {
                System.out.println("No hay departamentos.");
            }
            for (Departamento depto : departamentos) {
                System.out.println(depto);
            }
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
