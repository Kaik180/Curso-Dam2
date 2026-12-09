import 'package:go_router/go_router.dart';
import 'package:proyectito2/screens/pantalla1.dart';
import 'package:proyectito2/screens/pantalla2.dart';
import 'package:proyectito2/screens/pantalla3.dart';

class AppRouter {
  static final GoRouter router = GoRouter(
    initialLocation: '/pantalla1',
    routes: [
      GoRoute(
        path: '/pantalla1',
        builder: (context, state) => const Pantalla1(),
      ),
      GoRoute(
        path: '/pantalla2',
        builder: (context, state) => const Pantalla2(),
      ),
      GoRoute(
        path: '/pantalla3',
        builder: (context, state) => const Pantalla3(),
      ),
    ],
  );
}
