package com.mutxamel.secops.Proyecto.modelo;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.Transient;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
@Table(name = "departamentos")
public class Departamento {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "nombre", nullable = false, unique = true, length = 60)
    private String nombre;

    // Reto 2: columna numeric(10,2); admite null en los registros existentes
    @Column(precision = 10, scale = 2)
    private BigDecimal presupuesto;

    // Reto 2: solo existe en Java, no genera columna
    @Transient
    private LocalDateTime ultimaLectura;

    protected Departamento() {
    }

    public Departamento(String nombre) {
        this.nombre = nombre;
    }

    public Long getId() {
        return id;
    }

    private void setId(Long id) {
        this.id = id;
    }

    public String getNombre() {
        return nombre;
    }

    public void setNombre(String nombre) {
        this.nombre = nombre;
    }

    public BigDecimal getPresupuesto() {
        return presupuesto;
    }

    public void setPresupuesto(BigDecimal presupuesto) {
        this.presupuesto = presupuesto;
    }

    public LocalDateTime getUltimaLectura() {
        return ultimaLectura;
    }

    public void setUltimaLectura(LocalDateTime ultimaLectura) {
        this.ultimaLectura = ultimaLectura;
    }

    @Override
    public String toString() {
        return "Departamento [id=" + id + ", nombre=" + nombre + ", presupuesto=" + presupuesto + "]";
    }
}
