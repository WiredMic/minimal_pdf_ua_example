{
  stdenvNoCC,
  typst,
  python3,
}:

stdenvNoCC.mkDerivation {
  pname = "minial-pdf-ua";
  version = "0.0.1";

  src = ./.;

  nativeBuildInputs = [
    typst
    (python3.withPackages (ps: [ ps.pdfminer-six ]))
  ];

  buildPhase = ''
    typst compile main.typ --pdf-standard ua-1
    python3 get_pdf_structure.py main.pdf
  '';

  installPhase = ''
    mkdir $out
    cp main.pdf $out/main.pdf
    cp pdf_structure.txt $out/pdf_structure.txt
    cp pdf_raw.txt $out/pdf_raw.txt
  '';

}
