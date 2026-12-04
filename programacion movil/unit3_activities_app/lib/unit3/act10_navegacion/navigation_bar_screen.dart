import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/screen_1.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/screen_2.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/screen_3.dart';

// UNIT 03 - Flutter resumido 4.1
// ACTIVIDAD (parte 1): Ejemplo de las tres pantallas con NavigationBar.
class NavigationBarScreen extends StatefulWidget {
  const NavigationBarScreen({super.key});

  @override
  State<NavigationBarScreen> createState() => _NavigationBarScreenState();
}

class _NavigationBarScreenState extends State<NavigationBarScreen> {
  int currentIndex = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: [
          const Text("Screen 1"),
          const Text("Screen 2"),
          const Text("Screen 3"),
        ][currentIndex],
      ),
      bottomNavigationBar: NavigationBar(
        onDestinationSelected: (int index) {
          setState(() {
            currentIndex = index;
          });
        },
        selectedIndex: currentIndex,
        destinations: const <Widget>[
          NavigationDestination(
            icon: Icon(Icons.people),
            selectedIcon: Icon(Icons.people_outline),
            label: "S1",
          ),
          NavigationDestination(
            icon: Icon(Icons.people),
            selectedIcon: Icon(Icons.people_outline),
            label: "S2",
          ),
          NavigationDestination(
            icon: Icon(Icons.people),
            selectedIcon: Icon(Icons.people_outline),
            label: "S3",
          ),
        ],
      ),
      body: const <Widget>[
        Center(child: Screen1()),
        Center(child: Screen2()),
        Center(child: Screen3()),
      ][currentIndex],
    );
  }
}
