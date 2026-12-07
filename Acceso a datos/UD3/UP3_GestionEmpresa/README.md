# Proyecto UP3: Correspondencia objeto-relacional (UP3_GestionEmpresa)

**Módulo:** Acceso a Datos (2.º DAM)  
**Curso:** 2026/2027  
**Nombre del Proyecto Maven:** `UP3_GestionEmpresa`  

---

## Sesión 1

### Práctica 1: ¿ORM (JPA/Hibernate) o JDBC directo?

1. **Gestión empresarial con 25 entidades:** JPA/Hibernate.  
   Hay muchas relaciones y CRUD frecuente; el ORM evita escribir y mantener SQL repetitivo.
2. **Carga nocturna de 3 millones de registros:** JDBC puro.  
   Con inserciones por lotes se evita el coste de crear y gestionar un objeto por registro.
3. **Producto para PostgreSQL y Oracle:** JPA/Hibernate.  
   Hibernate genera el SQL de cada gestor, así que cambia la configuración y no el código.
4. **Informe financiero con funciones de PostgreSQL:** combinación.  
   JPA para el resto de la aplicación y SQL nativo para el informe, que usa funciones propias.

### Práctica 2: laboratorio de transacciones

Antes, crear la tabla `cuentas_prueba` en pgAdmin con el script de los apuntes.

| Prueba | Saldos de Ana / Luis |
|---|---|
| `ROLLBACK` en pgAdmin | 500.00 / 500.00 |
| `COMMIT` en pgAdmin | 400.00 / 600.00 |
| `MainTransaccionPrueba` | 300.00 / 700.00 |
| `MainTransaccionPrueba` con el fallo simulado | 300.00 / 700.00 (rollback) |

Al terminar: `DROP TABLE cuentas_prueba;`

---

## Sesión 2

### Operaciones realizadas

Mapeo de las entidades `Departamento` (tabla `departamentos`) y `Empleado` (tabla `empleados`)
y operaciones CRUD de ambas, con una consulta JPQL para listar. Base de datos
`up3_hibernate`; antes de ejecutar, sustituir `TU_CONTRASENA` en `persistence.xml`.

### Clases, argumentos y resultados

| Clase | Argumentos | Resultado |
|---|---|---|
| `MainHolaMundo` | — | `PostgreSQL responde: 1` |
| `MainCrearDepartamentos` | — | Crea I+D, MARKETING y SISTEMAS |
| `MainRecuperarDepartamento` | `1` | Muestra I+D |
| `MainRecuperarDepartamento` | `9999` | No existe departamento con id 9999 |
| `MainModificarDepartamento` | `2 "MARKETING DIGITAL"` | Cambia el nombre |
| `MainBorrarDepartamento` | `3` | Borra SISTEMAS |
| `MainListarDepartamentos` | — | I+D y MARKETING DIGITAL |
| `MainCrearEmpleados` | — | Crea Ana, Luis y Marta |
| `MainRecuperarEmpleado` | `1` | Muestra Ana |
| `MainModificarEmpleado` | `2 2300.00` | Cambia el salario de Luis |
| `MainBorrarEmpleado` | `3` | Borra a Marta |
| `MainListarEmpleados` | — | Ana y Luis |

### Evidencias

Capturas de consola y pgAdmin en `docs/img/`.
