package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Empleado;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;

import java.util.List;

public class MainListarEmpleados {

    public static void main(String[] args) {
        EntityManager em = GestionPersistencia.crearEntityManager();
        try {
            List<Empleado> empleados = em.createQuery(
                    "SELECT e FROM Empleado e", Empleado.class
            ).getResultList();

            if (empleados.isEmpty()) {
                System.out.println("No hay empleados.");
            }
            for (Empleado empleado : empleados) {
                System.out.println(empleado);
            }
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
