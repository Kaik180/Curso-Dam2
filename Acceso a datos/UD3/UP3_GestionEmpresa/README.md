# Proyecto UP3: Correspondencia objeto-relacional (UP3_GestionEmpresa)

**Módulo:** Acceso a Datos (2.º DAM)  
**Curso:** 2026/2027  
**Nombre del Proyecto Maven:** `UP3_GestionEmpresa`  

---

## 📋 1. Descripción del Proyecto

Capa de persistencia de una aplicación de gestión interna de una empresa, desarrollada con
JPA (Jakarta Persistence), Hibernate 6.6.4 y PostgreSQL.

* **Tarea 0:** proyecto Maven, `persistence.xml` (`up3_pu`), `GestionPersistencia` y `MainHolaMundo`.
* **Sesión 1:** transacciones con `EntityTransaction` (`MainTransaccionPrueba`).
* **Sesión 2:** mapeo de `Departamento` y `Empleado`, CRUD completo y consultas JPQL.

```
src/main/java/com/mutxamel/secops/Proyecto
├── app/      Programas Main (cada uno se ejecuta por separado)
├── modelo/   Entidades: CuentaPrueba, Departamento, Empleado
└── util/     GestionPersistencia (EntityManagerFactory única)
src/main/resources/META-INF/persistence.xml
```

---

## 🗄️ 2. Base de Datos (PostgreSQL)

1. Ejecutar `01_crear_bd.sql` en pgAdmin (crea `up3_hibernate`).
2. Solo para la Sesión 1: ejecutar `02_cuentas_prueba.sql` sobre `up3_hibernate`.
3. Las tablas `departamentos` y `empleados` las genera Hibernate (`hbm2ddl.auto=update`).

---

## ⚙️ 3. Configuración

Copiar `config.example.properties` como `config.properties` (no se sube a Git) y poner la
contraseña local. Sus valores sustituyen a los de `persistence.xml`:

```properties
db.url=jdbc:postgresql://localhost:5432/up3_hibernate
db.user=postgres
db.password=TU_CLAVE_LOCAL
```

Abrir la carpeta `UP3_GestionEmpresa` en IntelliJ IDEA (JDK 17 o superior) y pulsar
**Reload All Maven Projects**.

---

## ▶️ 4. Ejecución

Los argumentos se indican en **Run → Edit Configurations → Program arguments**.
Los ids de la tabla son orientativos: usar los que muestre la consola.

| Clase | Argumentos | Resultado esperado |
|---|---|---|
| `MainHolaMundo` | — | `PostgreSQL responde: 1` |
| `MainTransaccionPrueba` | — | Transfiere 100 € de Ana a Luis (commit) |
| `MainTransaccionPrueba` | `fallo` | Rollback; los saldos no cambian |
| `MainCrearDepartamentos` | — | Crea I+D, MARKETING y SISTEMAS |
| `MainRecuperarDepartamento` | `1` | Muestra I+D |
| `MainRecuperarDepartamento` | `9999` | No existe |
| `MainModificarDepartamento` | `2 "MARKETING DIGITAL"` | Cambia el nombre |
| `MainBorrarDepartamento` | `3` | Borra SISTEMAS |
| `MainListarDepartamentos` | — | I+D y MARKETING DIGITAL |
| `MainCrearEmpleados` | — | Crea Ana, Luis y Marta |
| `MainRecuperarEmpleado` | `1` | Muestra Ana |
| `MainModificarEmpleado` | `2 2300.00` | Cambia el salario de Luis |
| `MainBorrarEmpleado` | `3` | Borra a Marta |
| `MainListarEmpleados` | — | Ana y Luis |

Casos de error: sin argumentos, con `abc` como id o con un id inexistente.

---

## 🧪 5. Retos de consolidación

1. **Integridad y rollback:** ejecutar `MainCrearDepartamentos` por segunda vez (antes de
   renombrar o borrar). Salta la restricción `UNIQUE`, se hace `rollback()` y no se guarda nada.
2. **BigDecimal y `@Transient`:** `Departamento.presupuesto` genera la columna
   `numeric(10,2)`; `ultimaLectura` no genera columna.
3. **Validación del esquema:** cambiar temporalmente `hbm2ddl.auto` a `validate`, ejecutar
   `MainRecuperarDepartamento` y volver a dejarlo en `update`.

---

## 📸 6. Evidencias

Pendientes: guardar las capturas de consola y pgAdmin en `docs/img/` y enlazarlas aquí.
