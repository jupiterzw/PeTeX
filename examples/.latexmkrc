$pdf_mode = 5;
$xelatex = 'xelatex -synctex=1 %O %S';
$do_cd = 1;
$out_dir = '../build';
@default_files = ('beamer.tex', 'lecture.tex', 'sheet.tex');
ensure_path('TEXINPUTS', '../styles');
1;
