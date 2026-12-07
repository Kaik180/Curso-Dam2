package com.mutxamel.secops.Proyecto.app;

import com.mutxamel.secops.Proyecto.modelo.Departamento;
import com.mutxamel.secops.Proyecto.util.GestionPersistencia;
import jakarta.persistence.EntityManager;

import java.time.LocalDateTime;

public class MainRecuperarDepartamento {

    public static void main(String[] args) {
        if (args.length < 1) {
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
        try {
            Departamento depto = em.find(Departamento.class, idDepto);
            if (depto != null) {
                depto.setUltimaLectura(LocalDateTime.now());
                System.out.printf("Departamento con id %d: %s%n", idDepto, depto);
                System.out.println("Última lectura (no persistida): " + depto.getUltimaLectura());
            } else {
                System.out.printf("No existe departamento con id %d.%n", idDepto);
            }
        } finally {
            em.close();
            GestionPersistencia.cerrar();
        }
    }
}
