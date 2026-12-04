import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit4/act05_drift/componente_form_screen.dart';
import 'package:unit3_activities_app/unit4/act05_drift/database/app_database.dart';

// UNIT 04 - Flutter avanzado resumido 2.5 (Drift)
// ACTIVIDAD: App con dos ventanas. La primera muestra los componentes de
// ordenador con opción de borrar o editar, y un botón para crear nuevos.
// La segunda sirve para añadir y también para editar (según la id).
class ComponentesScreen extends StatefulWidget {
  const ComponentesScreen({super.key});

  @override
  State<ComponentesScreen> createState() => _ComponentesScreenState();
}

class _ComponentesScreenState extends State<ComponentesScreen> {
  final AppDatabase db = AppDatabase();

  @override
  void dispose() {
    db.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Componentes de ordenador')),
      floatingActionButton: FloatingActionButton(
        // Sin componente => modo crear
        onPressed: () => Navigator.push(
          context,
          MaterialPageRoute(builder: (context) => ComponenteFormScreen(db: db)),
        ),
        child: const Icon(Icons.add),
      ),
      body: StreamBuilder<List<Componente>>(
        stream: db.watchComponentes(),
        builder: (context, snapshot) {
          final componentes = snapshot.data ?? [];

          if (componentes.isEmpty) {
            return const Center(child: Text('Pulsa + para añadir un componente'));
          }
          return ListView.builder(
            itemCount: componentes.length,
            itemBuilder: (context, index) {
              final componente = componentes[index];
              return ListTile(
                title: Text('${componente.tipo} - ${componente.marca}'),
                subtitle: Text(
                  '${componente.descripcion}\n'
                  'Año: ${componente.anyo} · Coste: ${componente.coste} €',
                ),
                isThreeLine: true,
                trailing: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    IconButton(
                      icon: const Icon(Icons.edit),
                      // Con componente => modo editar
                      onPressed: () => Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (context) =>
                              ComponenteFormScreen(db: db, componente: componente),
                        ),
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.delete),
                      onPressed: () => db.deleteComponente(componente.id),
                    ),
                  ],
                ),
              );
            },
          );
        },
      ),
    );
  }
}
