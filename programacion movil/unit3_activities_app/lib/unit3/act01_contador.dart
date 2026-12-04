import 'package:flutter/material.dart';

// UNIT 03 - 01 Introduction to widgets
// ACTIVITY: Añadir un botón para decrementar el contador y otro para ponerlo a 0.
class Act01Contador extends StatefulWidget {
  const Act01Contador({super.key});

  @override
  State<Act01Contador> createState() => _Act01ContadorState();
}

class _Act01ContadorState extends State<Act01Contador> {
  int counter = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('My first app')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Text('You have pushed the button this many times:'),
            Text('$counter', style: const TextStyle(fontSize: 40)),
          ],
        ),
      ),
      // floatingActionButton puede contener un Row con varios botones
      floatingActionButtonLocation: FloatingActionButtonLocation.centerFloat,
      floatingActionButton: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          FloatingActionButton(
            heroTag: 'decrement',
            onPressed: () {
              setState(() {
                counter--;
              });
            },
            child: const Icon(Icons.remove),
          ),
          const SizedBox(width: 10),
          FloatingActionButton(
            heroTag: 'reset',
            onPressed: () {
              setState(() {
                counter = 0;
              });
            },
            child: const Icon(Icons.refresh),
          ),
          const SizedBox(width: 10),
          FloatingActionButton(
            heroTag: 'increment',
            onPressed: () {
              setState(() {
                counter++;
              });
            },
            child: const Icon(Icons.add),
          ),
        ],
      ),
    );
  }
}
