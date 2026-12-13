p = 'app/src/main/java/ru/urok/widget/Recognizer.java'
s = open(p, encoding='utf-8').read()

def swap(old, new):
    global s
    assert old in s, old
    s = s.replace(old, new)

swap('for (int i = 0; i + 1 < rows.size(); i++) {',
     'int target = findRow(rows, v, cls);\n        for (int i = 0; i + 1 < rows.size(); i++) {')
swap('if (cols.size() < 3) continue;', 'if (cols.size() < 3 || i != target) continue;')
swap('if (!norm(read(cols.get(0) + 5, top + 5, cols.get(1) - 5, bottom - 5)).equals(norm(cls))) continue;', '')

swap('private Result parse(String cls)', '''private int findRow(List<Integer> rows, List<Integer> v, String cls) throws Exception {
        String want = norm(cls);
        String grade = want.replaceAll("[^0-9]", "");
        List<Integer> same = new ArrayList<>();
        StringBuilder seen = new StringBuilder();
        for (int i = 0; i + 1 < rows.size(); i++) {
            int top = rows.get(i), bottom = rows.get(i + 1);
            if (bottom - top < 30) continue;
            String label = norm(label(v.get(0) + 8, top + 8, v.get(1) - 8, bottom - 8));
            if (label.equals(want)) return i;
            seen.append(label).append(' ');
            if (label.startsWith(grade)) same.add(i);
        }
        int pos = "АБВГДЕ".indexOf(want.substring(want.length() - 1));
        if (same.size() == 6 && pos >= 0) return same.get(pos);
        throw new Exception("Не нашлась строка класса " + cls + ". Прочитано: " + seen);
    }

    private String label(int x0, int y0, int x1, int y1) {
        int left = x1, right = x0, up = y1, down = y0;
        for (int y = y0; y < y1; y++)
            for (int x = x0; x < x1; x++)
                if (d(x, y)) {
                    left = Math.min(left, x);
                    right = Math.max(right, x);
                    up = Math.min(up, y);
                    down = Math.max(down, y);
                }
        if (right - left < 8 || down - up < 8) return "";
        Bitmap crop = Bitmap.createBitmap(img, left, up, right - left + 1, down - up + 1);
        Bitmap big = Bitmap.createBitmap(crop.getWidth() * 3 + 60, crop.getHeight() * 3 + 60, Bitmap.Config.ARGB_8888);
        Canvas cv = new Canvas(big);
        cv.drawColor(Color.WHITE);
        cv.drawBitmap(crop, null, new Rect(30, 30, big.getWidth() - 30, big.getHeight() - 30), new Paint(Paint.FILTER_BITMAP_FLAG));
        tess.setVariable("tessedit_char_whitelist", "0123456789АБВГДЕ");
        tess.setPageSegMode(TessBaseAPI.PageSegMode.PSM_SINGLE_LINE);
        tess.setImage(big);
        String t = tess.getUTF8Text();
        tess.setVariable("tessedit_char_whitelist", "");
        return t == null ? "" : t;
    }

    private Result parse(String cls)''')

open(p, 'w', encoding='utf-8').write(s)
