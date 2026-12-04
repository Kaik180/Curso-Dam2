import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/screen_1.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/screen_2.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/screen_3.dart';

// UNIT 03 - Flutter resumido 4.1
// ACTIVIDAD (parte 2): El mismo ejemplo convertido a NavigationRail.
class NavigationRailScreen extends StatefulWidget {
  const NavigationRailScreen({super.key});

  @override
  State<NavigationRailScreen> createState() => _NavigationRailScreenState();
}

class _NavigationRailScreenState extends State<NavigationRailScreen> {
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
      body: Row(
        children: [
          NavigationRail(
            onDestinationSelected: (int index) {
              setState(() {
                currentIndex = index;
              });
            },
            selectedIndex: currentIndex,
            labelType: NavigationRailLabelType.all,
            destinations: const <NavigationRailDestination>[
              NavigationRailDestination(
                icon: Icon(Icons.people),
                selectedIcon: Icon(Icons.people_outline),
                label: Text("S1"),
              ),
              NavigationRailDestination(
                icon: Icon(Icons.people),
                selectedIcon: Icon(Icons.people_outline),
                label: Text("S2"),
              ),
              NavigationRailDestination(
                icon: Icon(Icons.people),
                selectedIcon: Icon(Icons.people_outline),
                label: Text("S3"),
              ),
            ],
          ),
          Expanded(
            child: const <Widget>[
              Center(child: Screen1()),
              Center(child: Screen2()),
              Center(child: Screen3()),
            ][currentIndex],
          ),
        ],
      ),
    );
  }
}
