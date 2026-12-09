import 'package:drift/drift.dart';
import 'package:drift_flutter/drift_flutter.dart';

part 'app_database.g.dart';

class Productos extends Table {
  IntColumn get id => integer().autoIncrement()();
  TextColumn get tipo => text().withLength(min: 1)();
  TextColumn get nombre => text().withLength(min: 1)();
  TextColumn get descripcion => text().withLength(min: 1)();
  // ignore: recursive_getters
  RealColumn get precio => real().check(precio.isBiggerThanValue(0))();
}

@DriftDatabase(tables: [Productos])
class AppDatabase extends _$AppDatabase {
  AppDatabase() : super(driftDatabase(name: 'productos'));

  @override
  int get schemaVersion => 1;
}
