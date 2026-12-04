import 'package:flutter/material.dart';

// UNIT 03 - Flutter resumido 1.2
// ACTIVIDAD: Crea una AppBar con los diferentes elementos rellenados.
class Act03AppBar extends StatelessWidget {
  const Act03AppBar({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('App Bar'),
        backgroundColor: Colors.amber,
        foregroundColor: Colors.black,
        centerTitle: true,
        elevation: 4,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.maybePop(context),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: () => debugPrint('search pushed'),
          ),
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: () => debugPrint('settings pushed'),
          ),
        ],
        bottom: const PreferredSize(
          preferredSize: Size.fromHeight(30),
          child: Text('Esto es el bottom de la AppBar'),
        ),
      ),
      body: const Center(child: Text('Hello World')),
      floatingActionButton: FloatingActionButton(
        onPressed: () => debugPrint('action pushed'),
        child: const Icon(Icons.add),
      ),
    );
  }
}
