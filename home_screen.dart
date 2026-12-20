import 'package:flutter/material.dart';
import '../services/local_store.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override State<HomeScreen> createState() => _HomeScreenState();
}
class _HomeScreenState extends State<HomeScreen> {
  int queued = 0;
  @override void initState() { super.initState(); _load(); }
  Future<void> _load() async { final n = await LocalStore.pendingCount(); if (mounted) setState(() => queued = n); }
  @override Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('AgriTrack'), actions: [IconButton(onPressed: _load, icon: const Icon(Icons.sync))]),
    body: RefreshIndicator(onRefresh: _load, child: ListView(padding: const EdgeInsets.all(16), children: [
      Card(color: const Color(0xFFE5F3E9), child: const Padding(padding: EdgeInsets.all(18), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text('Farm overview', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
        SizedBox(height: 6), Text('Record work and review farm activity from your Android device.'),
      ]))),
      const SizedBox(height: 12),
      _tile(Icons.people_alt, 'Workers', 'Register and manage farm workers'),
      _tile(Icons.fact_check, 'Attendance', 'Record daily attendance'),
      _tile(Icons.payments, 'Payroll', 'Daily wages in KES; overtime entered manually'),
      _tile(Icons.point_of_sale, 'Commodity sales', 'Record quantities and selling prices'),
      _tile(Icons.calendar_month, 'Farm planning', 'Schedule activities and assignments'),
      Card(child: ListTile(leading: const Icon(Icons.cloud_sync), title: const Text('Pending synchronisation'), trailing: Text('$queued'))),
      const Padding(padding: EdgeInsets.all(8), child: Text('Offline records remain on this device until synchronisation succeeds.', style: TextStyle(color: Colors.black54))),
    ])),
  );
  Widget _tile(IconData icon, String title, String subtitle) => Card(child: ListTile(leading: Icon(icon, color: const Color(0xFF237A45)), title: Text(title), subtitle: Text(subtitle), trailing: const Icon(Icons.chevron_right), onTap: () => ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$title module is being connected to the API.')))));
}
