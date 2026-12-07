package com.mutxamel.secops.Proyecto.modelo;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.math.BigDecimal;

@Entity
@Table(name = "cuentas_prueba")
public class CuentaPrueba {

    // Integer porque el script de la Sesión 1 crea la columna como SERIAL
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(nullable = false, unique = true, length = 50)
    private String titular;

    @Column(nullable = false, precision = 10, scale = 2)
    private BigDecimal saldo;

    protected CuentaPrueba() {
    }

    public CuentaPrueba(String titular, BigDecimal saldo) {
        this.titular = titular;
        this.saldo = saldo;
    }

    public Integer getId() {
        return id;
    }

    public String getTitular() {
        return titular;
    }

    public void setTitular(String titular) {
        this.titular = titular;
    }

    public BigDecimal getSaldo() {
        return saldo;
    }

    public void setSaldo(BigDecimal saldo) {
        this.saldo = saldo;
    }

    @Override
    public String toString() {
        return "CuentaPrueba [id=" + id + ", titular=" + titular + ", saldo=" + saldo + "]";
    }
}
