# Proyecto UP3: Correspondencia objeto-relacional (UP3_GestionEmpresa)

**Módulo:** Acceso a Datos (2.º DAM)  
**Curso:** 2026/2027  
**Nombre del Proyecto Maven:** `UP3_GestionEmpresa`  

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
