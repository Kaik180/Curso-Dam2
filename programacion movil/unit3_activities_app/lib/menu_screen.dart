import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

// Menú principal con todas las actividades de la UNIT 03 y la UNIT 04
class MenuScreen extends StatelessWidget {
  const MenuScreen({super.key});

  // Cada actividad: título y ruta
  static const List<(String, String)> unit3 = [
    ('01. Contador: decrementar y reset', '/u3/act01'),
    ('02. Hello World y Align', '/u3/act02'),
    ('03. AppBar con todos sus elementos', '/u3/act03'),
    ('04. Stateful: cambiar color de fondo', '/u3/act04'),
    ('05. FutureBuilder con la API healthys', '/u3/act05'),
    ('06. Una pantalla por endpoint (push/pop)', '/u3/act06'),
    ('07. Una pantalla que recibe el URI', '/u3/act07'),
    ('09. Pantalla para cambiar el color (pop con valor)', '/u3/act09'),
    ('10a. NavigationBar', '/u3/act10/bar'),
    ('10b. NavigationRail (11. diálogo par en Screen 3)', '/u3/act10/rail'),
    ('12. go_router /Screen/:nombre', '/Screen/Pepe'),
    ('13. ShellRoute con 4 pantallas', '/act13/s1'),
  ];

  static const List<(String, String)> unit4 = [
    ('01. ValueNotifier: nombre en 2 pantallas', '/u4/act01'),
    ('02. Riverpod: texto y contador en 3 pantallas', '/u4/act02'),
    ('03. AsyncNotifier: endpoint de la API', '/u4/act03'),
    ('05. Drift: componentes de ordenador', '/u4/act05'),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Actividades PMDM')),
      body: ListView(
        children: [
          const ListTile(title: Text('UNIT 03', style: TextStyle(fontWeight: FontWeight.bold))),
          for (final (titulo, ruta) in unit3)
            ListTile(
              title: Text(titulo),
              onTap: () => context.push(ruta),
            ),
          const Divider(),
          const ListTile(title: Text('UNIT 04', style: TextStyle(fontWeight: FontWeight.bold))),
          for (final (titulo, ruta) in unit4)
            ListTile(
              title: Text(titulo),
              onTap: () => context.push(ruta),
            ),
        ],
      ),
    );
  }
}
