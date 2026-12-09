import 'package:drift/drift.dart';
import 'package:drift_flutter/drift_flutter.dart';

// Archivo generado con: dart run build_runner build
part 'app_database.g.dart';

// Producto de supermercado: ningún campo vacío y precio mayor que 0
class Productos extends Table {
  IntColumn get id => integer().autoIncrement()();
  TextColumn get tipo =>
      // ignore: recursive_getters
      text().check(tipo.trim().length.isBiggerThanValue(0))();
  TextColumn get nombre =>
      // ignore: recursive_getters
      text().check(nombre.trim().length.isBiggerThanValue(0))();
  TextColumn get descripcion =>
      // ignore: recursive_getters
      text().check(descripcion.trim().length.isBiggerThanValue(0))();
  RealColumn get precio =>
      // ignore: recursive_getters
      real().check(precio.isBiggerThanValue(0))();
}

@DriftDatabase(tables: [Productos])
class AppDatabase extends _$AppDatabase {
  AppDatabase([QueryExecutor? executor])
      : super(executor ??
            driftDatabase(
              name: 'productos_database',
              web: DriftWebOptions(
                sqlite3Wasm: Uri.parse('sqlite3.wasm'),
                driftWorker: Uri.parse('drift_worker.js'),
              ),
            ));

  @override
  int get schemaVersion => 1;

  // operaciones CRUD
  Future<void> addProducto(
      String tipo, String nombre, String descripcion, double precio) {
    return managers.productos.create(
      (item) => item(
        tipo: tipo,
        nombre: nombre,
        descripcion: descripcion,
        precio: precio,
      ),
    );
  }

  Stream<List<Producto>> watchProductos() {
    return managers.productos.watch();
  }

  Future<void> updateProducto(
      int id, String tipo, String nombre, String descripcion, double precio) {
    return managers.productos.filter((f) => f.id.equals(id)).update(
          (item) => item(
            tipo: Value(tipo),
            nombre: Value(nombre),
            descripcion: Value(descripcion),
            precio: Value(precio),
          ),
        );
  }

  Future<void> deleteProducto(int id) {
    return managers.productos.filter((f) => f.id.equals(id)).delete();
  }
}
