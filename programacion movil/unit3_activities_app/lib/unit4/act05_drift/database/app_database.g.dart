// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'app_database.dart';

// ignore_for_file: type=lint
class $ComponentesTable extends Componentes
    with TableInfo<$ComponentesTable, Componente> {
  @override
  final GeneratedDatabase attachedDatabase;
  final String? _alias;
  $ComponentesTable(this.attachedDatabase, [this._alias]);
  static const VerificationMeta _idMeta = const VerificationMeta('id');
  @override
  late final GeneratedColumn<int> id = GeneratedColumn<int>(
    'id',
    aliasedName,
    false,
    hasAutoIncrement: true,
    type: DriftSqlType.int,
    requiredDuringInsert: false,
    defaultConstraints: GeneratedColumn.constraintIsAlways(
      'PRIMARY KEY AUTOINCREMENT',
    ),
  );
  static const VerificationMeta _tipoMeta = const VerificationMeta('tipo');
  @override
  late final GeneratedColumn<String> tipo = GeneratedColumn<String>(
    'tipo',
    aliasedName,
    false,
    type: DriftSqlType.string,
    requiredDuringInsert: true,
  );
  static const VerificationMeta _descripcionMeta = const VerificationMeta(
    'descripcion',
  );
  @override
  late final GeneratedColumn<String> descripcion = GeneratedColumn<String>(
    'descripcion',
    aliasedName,
    false,
    type: DriftSqlType.string,
    requiredDuringInsert: true,
  );
  static const VerificationMeta _marcaMeta = const VerificationMeta('marca');
  @override
  late final GeneratedColumn<String> marca = GeneratedColumn<String>(
    'marca',
    aliasedName,
    false,
    type: DriftSqlType.string,
    requiredDuringInsert: true,
  );
  static const VerificationMeta _anyoMeta = const VerificationMeta('anyo');
  @override
  late final GeneratedColumn<int> anyo = GeneratedColumn<int>(
    'anyo',
    aliasedName,
    false,
    type: DriftSqlType.int,
    requiredDuringInsert: true,
  );
  static const VerificationMeta _costeMeta = const VerificationMeta('coste');
  @override
  late final GeneratedColumn<double> coste = GeneratedColumn<double>(
    'coste',
    aliasedName,
    false,
    type: DriftSqlType.double,
    requiredDuringInsert: true,
  );
  @override
  List<GeneratedColumn> get $columns => [
    id,
    tipo,
    descripcion,
    marca,
    anyo,
    coste,
  ];
  @override
  String get aliasedName => _alias ?? actualTableName;
  @override
  String get actualTableName => $name;
  static const String $name = 'componentes';
  @override
  VerificationContext validateIntegrity(
    Insertable<Componente> instance, {
    bool isInserting = false,
  }) {
    final context = VerificationContext();
    final data = instance.toColumns(true);
    if (data.containsKey('id')) {
      context.handle(_idMeta, id.isAcceptableOrUnknown(data['id']!, _idMeta));
    }
    if (data.containsKey('tipo')) {
      context.handle(
        _tipoMeta,
        tipo.isAcceptableOrUnknown(data['tipo']!, _tipoMeta),
      );
    } else if (isInserting) {
      context.missing(_tipoMeta);
    }
    if (data.containsKey('descripcion')) {
      context.handle(
        _descripcionMeta,
        descripcion.isAcceptableOrUnknown(
          data['descripcion']!,
          _descripcionMeta,
        ),
      );
    } else if (isInserting) {
      context.missing(_descripcionMeta);
    }
    if (data.containsKey('marca')) {
      context.handle(
        _marcaMeta,
        marca.isAcceptableOrUnknown(data['marca']!, _marcaMeta),
      );
    } else if (isInserting) {
      context.missing(_marcaMeta);
    }
    if (data.containsKey('anyo')) {
      context.handle(
        _anyoMeta,
        anyo.isAcceptableOrUnknown(data['anyo']!, _anyoMeta),
      );
    } else if (isInserting) {
      context.missing(_anyoMeta);
    }
    if (data.containsKey('coste')) {
      context.handle(
        _costeMeta,
        coste.isAcceptableOrUnknown(data['coste']!, _costeMeta),
      );
    } else if (isInserting) {
      context.missing(_costeMeta);
    }
    return context;
  }

  @override
  Set<GeneratedColumn> get $primaryKey => {id};
  @override
  Componente map(Map<String, dynamic> data, {String? tablePrefix}) {
    final effectivePrefix = tablePrefix != null ? '$tablePrefix.' : '';
    return Componente(
      id: attachedDatabase.typeMapping.read(
        DriftSqlType.int,
        data['${effectivePrefix}id'],
      )!,
      tipo: attachedDatabase.typeMapping.read(
        DriftSqlType.string,
        data['${effectivePrefix}tipo'],
      )!,
      descripcion: attachedDatabase.typeMapping.read(
        DriftSqlType.string,
        data['${effectivePrefix}descripcion'],
      )!,
      marca: attachedDatabase.typeMapping.read(
        DriftSqlType.string,
        data['${effectivePrefix}marca'],
      )!,
      anyo: attachedDatabase.typeMapping.read(
        DriftSqlType.int,
        data['${effectivePrefix}anyo'],
      )!,
      coste: attachedDatabase.typeMapping.read(
        DriftSqlType.double,
        data['${effectivePrefix}coste'],
      )!,
    );
  }

  @override
  $ComponentesTable createAlias(String alias) {
    return $ComponentesTable(attachedDatabase, alias);
  }
}

class Componente extends DataClass implements Insertable<Componente> {
  final int id;
  final String tipo;
  final String descripcion;
  final String marca;
  final int anyo;
  final double coste;
  const Componente({
    required this.id,
    required this.tipo,
    required this.descripcion,
    required this.marca,
    required this.anyo,
    required this.coste,
  });
  @override
  Map<String, Expression> toColumns(bool nullToAbsent) {
    final map = <String, Expression>{};
    map['id'] = Variable<int>(id);
    map['tipo'] = Variable<String>(tipo);
    map['descripcion'] = Variable<String>(descripcion);
    map['marca'] = Variable<String>(marca);
    map['anyo'] = Variable<int>(anyo);
    map['coste'] = Variable<double>(coste);
    return map;
  }

  ComponentesCompanion toCompanion(bool nullToAbsent) {
    return ComponentesCompanion(
      id: Value(id),
      tipo: Value(tipo),
      descripcion: Value(descripcion),
      marca: Value(marca),
      anyo: Value(anyo),
      coste: Value(coste),
    );
  }

  factory Componente.fromJson(
    Map<String, dynamic> json, {
    ValueSerializer? serializer,
  }) {
    serializer ??= driftRuntimeOptions.defaultSerializer;
    return Componente(
      id: serializer.fromJson<int>(json['id']),
      tipo: serializer.fromJson<String>(json['tipo']),
      descripcion: serializer.fromJson<String>(json['descripcion']),
      marca: serializer.fromJson<String>(json['marca']),
      anyo: serializer.fromJson<int>(json['anyo']),
      coste: serializer.fromJson<double>(json['coste']),
    );
  }
  @override
  Map<String, dynamic> toJson({ValueSerializer? serializer}) {
    serializer ??= driftRuntimeOptions.defaultSerializer;
    return <String, dynamic>{
      'id': serializer.toJson<int>(id),
      'tipo': serializer.toJson<String>(tipo),
      'descripcion': serializer.toJson<String>(descripcion),
      'marca': serializer.toJson<String>(marca),
      'anyo': serializer.toJson<int>(anyo),
      'coste': serializer.toJson<double>(coste),
    };
  }

  Componente copyWith({
    int? id,
    String? tipo,
    String? descripcion,
    String? marca,
    int? anyo,
    double? coste,
  }) => Componente(
    id: id ?? this.id,
    tipo: tipo ?? this.tipo,
    descripcion: descripcion ?? this.descripcion,
    marca: marca ?? this.marca,
    anyo: anyo ?? this.anyo,
    coste: coste ?? this.coste,
  );
  Componente copyWithCompanion(ComponentesCompanion data) {
    return Componente(
      id: data.id.present ? data.id.value : this.id,
      tipo: data.tipo.present ? data.tipo.value : this.tipo,
      descripcion: data.descripcion.present
          ? data.descripcion.value
          : this.descripcion,
      marca: data.marca.present ? data.marca.value : this.marca,
      anyo: data.anyo.present ? data.anyo.value : this.anyo,
      coste: data.coste.present ? data.coste.value : this.coste,
    );
  }

  @override
  String toString() {
    return (StringBuffer('Componente(')
          ..write('id: $id, ')
          ..write('tipo: $tipo, ')
          ..write('descripcion: $descripcion, ')
          ..write('marca: $marca, ')
          ..write('anyo: $anyo, ')
          ..write('coste: $coste')
          ..write(')'))
        .toString();
  }

  @override
  int get hashCode => Object.hash(id, tipo, descripcion, marca, anyo, coste);
  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      (other is Componente &&
          other.id == this.id &&
          other.tipo == this.tipo &&
          other.descripcion == this.descripcion &&
          other.marca == this.marca &&
          other.anyo == this.anyo &&
          other.coste == this.coste);
}

class ComponentesCompanion extends UpdateCompanion<Componente> {
  final Value<int> id;
  final Value<String> tipo;
  final Value<String> descripcion;
  final Value<String> marca;
  final Value<int> anyo;
  final Value<double> coste;
  const ComponentesCompanion({
    this.id = const Value.absent(),
    this.tipo = const Value.absent(),
    this.descripcion = const Value.absent(),
    this.marca = const Value.absent(),
    this.anyo = const Value.absent(),
    this.coste = const Value.absent(),
  });
  ComponentesCompanion.insert({
    this.id = const Value.absent(),
    required String tipo,
    required String descripcion,
    required String marca,
    required int anyo,
    required double coste,
  }) : tipo = Value(tipo),
       descripcion = Value(descripcion),
       marca = Value(marca),
       anyo = Value(anyo),
       coste = Value(coste);
  static Insertable<Componente> custom({
    Expression<int>? id,
    Expression<String>? tipo,
    Expression<String>? descripcion,
    Expression<String>? marca,
    Expression<int>? anyo,
    Expression<double>? coste,
  }) {
    return RawValuesInsertable({
      if (id != null) 'id': id,
      if (tipo != null) 'tipo': tipo,
      if (descripcion != null) 'descripcion': descripcion,
      if (marca != null) 'marca': marca,
      if (anyo != null) 'anyo': anyo,
      if (coste != null) 'coste': coste,
    });
  }

  ComponentesCompanion copyWith({
    Value<int>? id,
    Value<String>? tipo,
    Value<String>? descripcion,
    Value<String>? marca,
    Value<int>? anyo,
    Value<double>? coste,
  }) {
    return ComponentesCompanion(
      id: id ?? this.id,
      tipo: tipo ?? this.tipo,
      descripcion: descripcion ?? this.descripcion,
      marca: marca ?? this.marca,
      anyo: anyo ?? this.anyo,
      coste: coste ?? this.coste,
    );
  }

  @override
  Map<String, Expression> toColumns(bool nullToAbsent) {
    final map = <String, Expression>{};
    if (id.present) {
      map['id'] = Variable<int>(id.value);
    }
    if (tipo.present) {
      map['tipo'] = Variable<String>(tipo.value);
    }
    if (descripcion.present) {
      map['descripcion'] = Variable<String>(descripcion.value);
    }
    if (marca.present) {
      map['marca'] = Variable<String>(marca.value);
    }
    if (anyo.present) {
      map['anyo'] = Variable<int>(anyo.value);
    }
    if (coste.present) {
      map['coste'] = Variable<double>(coste.value);
    }
    return map;
  }

  @override
  String toString() {
    return (StringBuffer('ComponentesCompanion(')
          ..write('id: $id, ')
          ..write('tipo: $tipo, ')
          ..write('descripcion: $descripcion, ')
          ..write('marca: $marca, ')
          ..write('anyo: $anyo, ')
          ..write('coste: $coste')
          ..write(')'))
        .toString();
  }
}

abstract class _$AppDatabase extends GeneratedDatabase {
  _$AppDatabase(QueryExecutor e) : super(e);
  $AppDatabaseManager get managers => $AppDatabaseManager(this);
  late final $ComponentesTable componentes = $ComponentesTable(this);
  @override
  Iterable<TableInfo<Table, Object?>> get allTables =>
      allSchemaEntities.whereType<TableInfo<Table, Object?>>();
  @override
  List<DatabaseSchemaEntity> get allSchemaEntities => [componentes];
}

typedef $$ComponentesTableCreateCompanionBuilder =
    ComponentesCompanion Function({
      Value<int> id,
      required String tipo,
      required String descripcion,
      required String marca,
      required int anyo,
      required double coste,
    });
typedef $$ComponentesTableUpdateCompanionBuilder =
    ComponentesCompanion Function({
      Value<int> id,
      Value<String> tipo,
      Value<String> descripcion,
      Value<String> marca,
      Value<int> anyo,
      Value<double> coste,
    });

class $$ComponentesTableFilterComposer
    extends Composer<_$AppDatabase, $ComponentesTable> {
  $$ComponentesTableFilterComposer({
    required super.$db,
    required super.$table,
    super.joinBuilder,
    super.$addJoinBuilderToRootComposer,
    super.$removeJoinBuilderFromRootComposer,
  });
  ColumnFilters<int> get id => $composableBuilder(
    column: $table.id,
    builder: (column) => ColumnFilters(column),
  );

  ColumnFilters<String> get tipo => $composableBuilder(
    column: $table.tipo,
    builder: (column) => ColumnFilters(column),
  );

  ColumnFilters<String> get descripcion => $composableBuilder(
    column: $table.descripcion,
    builder: (column) => ColumnFilters(column),
  );

  ColumnFilters<String> get marca => $composableBuilder(
    column: $table.marca,
    builder: (column) => ColumnFilters(column),
  );

  ColumnFilters<int> get anyo => $composableBuilder(
    column: $table.anyo,
    builder: (column) => ColumnFilters(column),
  );

  ColumnFilters<double> get coste => $composableBuilder(
    column: $table.coste,
    builder: (column) => ColumnFilters(column),
  );
}

class $$ComponentesTableOrderingComposer
    extends Composer<_$AppDatabase, $ComponentesTable> {
  $$ComponentesTableOrderingComposer({
    required super.$db,
    required super.$table,
    super.joinBuilder,
    super.$addJoinBuilderToRootComposer,
    super.$removeJoinBuilderFromRootComposer,
  });
  ColumnOrderings<int> get id => $composableBuilder(
    column: $table.id,
    builder: (column) => ColumnOrderings(column),
  );

  ColumnOrderings<String> get tipo => $composableBuilder(
    column: $table.tipo,
    builder: (column) => ColumnOrderings(column),
  );

  ColumnOrderings<String> get descripcion => $composableBuilder(
    column: $table.descripcion,
    builder: (column) => ColumnOrderings(column),
  );

  ColumnOrderings<String> get marca => $composableBuilder(
    column: $table.marca,
    builder: (column) => ColumnOrderings(column),
  );

  ColumnOrderings<int> get anyo => $composableBuilder(
    column: $table.anyo,
    builder: (column) => ColumnOrderings(column),
  );

  ColumnOrderings<double> get coste => $composableBuilder(
    column: $table.coste,
    builder: (column) => ColumnOrderings(column),
  );
}

class $$ComponentesTableAnnotationComposer
    extends Composer<_$AppDatabase, $ComponentesTable> {
  $$ComponentesTableAnnotationComposer({
    required super.$db,
    required super.$table,
    super.joinBuilder,
    super.$addJoinBuilderToRootComposer,
    super.$removeJoinBuilderFromRootComposer,
  });
  GeneratedColumn<int> get id =>
      $composableBuilder(column: $table.id, builder: (column) => column);

  GeneratedColumn<String> get tipo =>
      $composableBuilder(column: $table.tipo, builder: (column) => column);

  GeneratedColumn<String> get descripcion => $composableBuilder(
    column: $table.descripcion,
    builder: (column) => column,
  );

  GeneratedColumn<String> get marca =>
      $composableBuilder(column: $table.marca, builder: (column) => column);

  GeneratedColumn<int> get anyo =>
      $composableBuilder(column: $table.anyo, builder: (column) => column);

  GeneratedColumn<double> get coste =>
      $composableBuilder(column: $table.coste, builder: (column) => column);
}

class $$ComponentesTableTableManager
    extends
        RootTableManager<
          _$AppDatabase,
          $ComponentesTable,
          Componente,
          $$ComponentesTableFilterComposer,
          $$ComponentesTableOrderingComposer,
          $$ComponentesTableAnnotationComposer,
          $$ComponentesTableCreateCompanionBuilder,
          $$ComponentesTableUpdateCompanionBuilder,
          (
            Componente,
            BaseReferences<_$AppDatabase, $ComponentesTable, Componente>,
          ),
          Componente,
          PrefetchHooks Function()
        > {
  $$ComponentesTableTableManager(_$AppDatabase db, $ComponentesTable table)
    : super(
        TableManagerState(
          db: db,
          table: table,
          createFilteringComposer: () =>
              $$ComponentesTableFilterComposer($db: db, $table: table),
          createOrderingComposer: () =>
              $$ComponentesTableOrderingComposer($db: db, $table: table),
          createComputedFieldComposer: () =>
              $$ComponentesTableAnnotationComposer($db: db, $table: table),
          updateCompanionCallback:
              ({
                Value<int> id = const Value.absent(),
                Value<String> tipo = const Value.absent(),
                Value<String> descripcion = const Value.absent(),
                Value<String> marca = const Value.absent(),
                Value<int> anyo = const Value.absent(),
                Value<double> coste = const Value.absent(),
              }) => ComponentesCompanion(
                id: id,
                tipo: tipo,
                descripcion: descripcion,
                marca: marca,
                anyo: anyo,
                coste: coste,
              ),
          createCompanionCallback:
              ({
                Value<int> id = const Value.absent(),
                required String tipo,
                required String descripcion,
                required String marca,
                required int anyo,
                required double coste,
              }) => ComponentesCompanion.insert(
                id: id,
                tipo: tipo,
                descripcion: descripcion,
                marca: marca,
                anyo: anyo,
                coste: coste,
              ),
          withReferenceMapper: (p0) => p0
              .map((e) => (e.readTable(table), BaseReferences(db, table, e)))
              .toList(),
          prefetchHooksCallback: null,
        ),
      );
}

typedef $$ComponentesTableProcessedTableManager =
    ProcessedTableManager<
      _$AppDatabase,
      $ComponentesTable,
      Componente,
      $$ComponentesTableFilterComposer,
      $$ComponentesTableOrderingComposer,
      $$ComponentesTableAnnotationComposer,
      $$ComponentesTableCreateCompanionBuilder,
      $$ComponentesTableUpdateCompanionBuilder,
      (
        Componente,
        BaseReferences<_$AppDatabase, $ComponentesTable, Componente>,
      ),
      Componente,
      PrefetchHooks Function()
    >;

class $AppDatabaseManager {
  final _$AppDatabase _db;
  $AppDatabaseManager(this._db);
  $$ComponentesTableTableManager get componentes =>
      $$ComponentesTableTableManager(_db, _db.componentes);
}
