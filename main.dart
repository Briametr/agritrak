import 'package:flutter/material.dart';
import 'screens/home_screen.dart';

void main() => runApp(const AgriTrackApp());

class AgriTrackApp extends StatelessWidget {
  const AgriTrackApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'AgriTrack',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF237A45)),
      useMaterial3: true, scaffoldBackgroundColor: const Color(0xFFF6F8F6)),
    home: const HomeScreen(),
  );
}
