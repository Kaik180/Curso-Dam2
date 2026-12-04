import 'package:drift/drift.dart';
import 'package:drift_flutter/drift_flutter.dart';

// Archivo generado con: dart run build_runner build --delete-conflicting-outputs
part 'app_database.g.dart';

// Tabla de componentes de ordenador
class Componentes extends Table {
  IntColumn get id => integer().autoIncrement()();
  TextColumn get tipo => text()();
  TextColumn get descripcion => text()();
  TextColumn get marca => text()();
  IntColumn get anyo => integer()();
  RealColumn get coste => real()();
}

@DriftDatabase(tables: [Componentes])
class AppDatabase extends _$AppDatabase {
  AppDatabase()
      : super(driftDatabase(
          name: 'componentes_database',
          web: DriftWebOptions(
            sqlite3Wasm: Uri.parse('sqlite3.wasm'),
            driftWorker: Uri.parse('drift_worker.js'),
          ),
        ));

  @override
  int get schemaVersion => 1;

  // operaciones CRUD
  Future<void> addComponente(
      String tipo, String descripcion, String marca, int anyo, double coste) {
    return managers.componentes.create(
      (item) => item(
        tipo: tipo,
        descripcion: descripcion,
        marca: marca,
        anyo: anyo,
        coste: coste,
      ),
    );
  }

  Stream<List<Componente>> watchComponentes() {
    return managers.componentes.watch();
  }

  Future<void> updateComponente(int id, String tipo, String descripcion,
      String marca, int anyo, double coste) {
    return managers.componentes.filter((f) => f.id.equals(id)).update(
          (item) => item(
            tipo: Value(tipo),
            descripcion: Value(descripcion),
            marca: Value(marca),
            anyo: Value(anyo),
            coste: Value(coste),
          ),
        );
  }

  Future<void> deleteComponente(int id) {
    return managers.componentes.filter((f) => f.id.equals(id)).delete();
  }
}
