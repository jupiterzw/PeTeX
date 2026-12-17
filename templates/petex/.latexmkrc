$pdf_mode = 5;
$xelatex = 'xelatex -synctex=1 %O %S';
# Run beside the wrapper so special characters in lesson folders stay out of TeX paths.
$do_cd = 1;
$out_dir = '../build';
@default_files = ('beamer.tex', 'lecture.tex', 'sheet.tex');
# Canonical input paths let SyncTeX find the writing files from either directory.
ensure_path('TEXINPUTS', Cwd::abs_path(-f 'metadata.tex' ? '.' : '..'));
1;
