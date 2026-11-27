# Panduan editing: menutup lip-sync jelek dengan B-roll

Dipelajari dari video referensi (gaya "faceless explainer"): potongan keras ke B-roll stok,
judul 2 baris di atas (serif miring kecil + sans tebal besar, kata kunci warna aksen), subtitle per kata tetap jalan.

## Alur per episode
1. `python3 tools/cek_lipsync.py video_lipsync.mp4 face_landmarker.task 0.4`
   → daftar detik "BURUK" (ada suara tapi mulut tertutup).
2. Lebarkan tiap rentang ke batas kata/kalimat terdekat (lihat words.json), minimal ±1,5 dtk per potongan.
3. Cari B-roll yang menggambarkan kalimatnya (Magnific stock, video portrait; premium 600 kredit, free 150).
4. Overlay B-roll (dimmed + vignette) di rentang itu, tambah judul 2 baris, subtitle per kata tetap.
5. Tambah punch-in zoom 1,15x di kalimat penekanan supaya ritme hidup.

## Episode 1 (v5)
- B-roll: 3,80–5,55 cowok main HP ("bikin story?"), 5,55–7,85 cowok main game ("jam 2 pagi?"),
  10,95–14,95 cewek sedih lihat HP ("bukan prioritas", "cowok yang beneran mau").
- Zoom: 7,85–10,95 dan 20,70–22,00.
