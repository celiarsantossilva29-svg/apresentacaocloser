"""
CR Invest PDF Generator Server
Generates premium PDF documents from simulation data using ReportLab
"""

from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfgen import canvas
from io import BytesIO
import json
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

# Premium Colors
GOLD = HexColor('#C9A227')
DARK = HexColor('#1a1a1a')
DARK_GREEN = HexColor('#2d3a2d')
LIGHT_GRAY = HexColor('#f5f5f5')
MEDIUM_GRAY = HexColor('#666666')
GREEN = HexColor('#2e7d32')
RED = HexColor('#c62828')

def format_currency(value):
    """Format value as Brazilian Real currency"""
    if value is None or value == 0:
        return "R$ 0,00"
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

class PDFGenerator:
    def __init__(self, buffer, data):
        self.buffer = buffer
        self.data = data
        self.width, self.height = A4
        self.styles = getSampleStyleSheet()
        self.setup_styles()
        
    def setup_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            'CoverTitle',
            parent=self.styles['Title'],
            fontSize=42,
            textColor=DARK,
            alignment=TA_CENTER,
            spaceAfter=10,
            fontName='Helvetica-Bold',
            letterSpacing=4
        ))
        
        self.styles.add(ParagraphStyle(
            'CoverSubtitle',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=MEDIUM_GRAY,
            alignment=TA_CENTER,
            spaceAfter=60,
            letterSpacing=2
        ))
        
        self.styles.add(ParagraphStyle(
            'CoverTagline',
            parent=self.styles['Normal'],
            fontSize=16,
            textColor=GOLD,
            alignment=TA_CENTER,
            spaceAfter=40,
            fontName='Helvetica-Oblique'
        ))
        
        self.styles.add(ParagraphStyle(
            'SectionTitle',
            parent=self.styles['Heading1'],
            fontSize=22,
            textColor=DARK,
            alignment=TA_CENTER,
            spaceAfter=30,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            'BodyText',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=MEDIUM_GRAY,
            alignment=TA_LEFT,
            spaceAfter=15,
            leading=18
        ))
        
        self.styles.add(ParagraphStyle(
            'GoldValue',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=GOLD,
            fontName='Helvetica-Bold'
        ))
        
    def draw_header_bar(self, c, title):
        """Draw premium header bar at top of page"""
        # Dark gradient background
        c.setFillColor(DARK)
        c.rect(0, self.height - 25*mm, self.width, 25*mm, fill=1)
        
        # Gold title
        c.setFillColor(GOLD)
        c.setFont('Helvetica-Bold', 16)
        c.drawString(20*mm, self.height - 18*mm, title)
        
    def draw_footer(self, c, text="CR INVEST - INVESTIMENTO E CONSÓRCIO | CNPJ: 41.285.485/0001-54"):
        """Draw footer at bottom of page"""
        c.setFillColor(HexColor('#cccccc'))
        c.setFont('Helvetica', 9)
        c.drawCentredString(self.width/2, 15*mm, text)
        
    def draw_gold_circle(self, c, x, y, number, size=20*mm):
        """Draw a gold circle with number"""
        c.setFillColor(GOLD)
        c.circle(x, y, size/2, fill=1)
        c.setFillColor(white)
        c.setFont('Helvetica-Bold', 18)
        c.drawCentredString(x, y - 6, str(number))
        
    def create_cover_page(self, c):
        """Create premium cover page"""
        # Tagline
        c.setFillColor(GOLD)
        c.setFont('Helvetica-Oblique', 16)
        c.drawCentredString(self.width/2, self.height - 100*mm, 
                           "Sua jornada rumo à liberdade financeira pode começar agora.")
        
        # Gold divider line
        c.setStrokeColor(GOLD)
        c.setLineWidth(3)
        c.line(self.width/2 - 40*mm, self.height - 120*mm, 
               self.width/2 + 40*mm, self.height - 120*mm)
        
        # Try to add logo
        logo_path = os.path.join(os.path.dirname(__file__), 'logo-clean.png')
        if os.path.exists(logo_path):
            try:
                c.drawImage(logo_path, self.width/2 - 30*mm, self.height - 180*mm, 
                           width=60*mm, height=40*mm, preserveAspectRatio=True, mask='auto')
            except:
                pass
        
        # Main title
        c.setFillColor(DARK)
        c.setFont('Helvetica-Bold', 42)
        c.drawCentredString(self.width/2, self.height - 200*mm, "CR INVEST")
        
        # Subtitle
        c.setFillColor(MEDIUM_GRAY)
        c.setFont('Helvetica', 14)
        c.drawCentredString(self.width/2, self.height - 215*mm, "CONSÓRCIOS E INVESTIMENTOS")
        
        # Footer
        c.setFillColor(HexColor('#999999'))
        c.setFont('Helvetica', 11)
        c.drawCentredString(self.width/2, 30*mm, f"CNPJ: 41.285.485/0001-54 | {datetime.now().strftime('%d/%m/%Y')}")
        
        c.showPage()
        
    def create_method_page(self, c):
        """Create method explanation page"""
        self.draw_header_bar(c, "MÉTODO CR INVEST")
        
        # Intro box
        c.setFillColor(LIGHT_GRAY)
        c.roundRect(20*mm, self.height - 90*mm, self.width - 40*mm, 40*mm, 5, fill=1)
        
        # Gold left border
        c.setFillColor(GOLD)
        c.rect(20*mm, self.height - 90*mm, 4, 40*mm, fill=1)
        
        # Intro text
        c.setFillColor(HexColor('#444444'))
        c.setFont('Helvetica', 12)
        text = "Metodologia comprovada em 5 etapas que transforma crédito em patrimônio"
        c.drawString(30*mm, self.height - 65*mm, text)
        text2 = "através de investimentos imobiliários estratégicos."
        c.drawString(30*mm, self.height - 75*mm, text2)
        
        # 5 Steps
        steps = [
            ("1", "OBTER", "Crédito"),
            ("2", "ALUGAR", "Renda"),
            ("3", "LUCROS", "Reinvestir"),
            ("4", "COMPRAR", "Mais imóveis"),
            ("5", "REPETIR", "O processo")
        ]
        
        step_width = (self.width - 40*mm) / 5
        y_pos = self.height - 150*mm
        
        for i, (num, title, desc) in enumerate(steps):
            x_pos = 20*mm + step_width/2 + i * step_width
            
            # Gold circle
            self.draw_gold_circle(c, x_pos, y_pos + 15*mm, num)
            
            # Step title
            c.setFillColor(DARK)
            c.setFont('Helvetica-Bold', 10)
            c.drawCentredString(x_pos, y_pos - 10*mm, title)
            
            # Step description
            c.setFillColor(MEDIUM_GRAY)
            c.setFont('Helvetica', 9)
            c.drawCentredString(x_pos, y_pos - 20*mm, desc)
        
        self.draw_footer(c)
        c.showPage()
        
    def create_cycles_page(self, c, cycles):
        """Create cycles projection page"""
        self.draw_header_bar(c, "PROJEÇÃO DE CICLOS")
        
        # Section title
        c.setFillColor(DARK)
        c.setFont('Helvetica-Bold', 20)
        c.drawCentredString(self.width/2, self.height - 50*mm, "Sua Evolução Patrimonial")
        
        y_pos = self.height - 75*mm
        
        for cycle in cycles[:4]:  # Max 4 cycles per page
            cycle_num = cycle.get('ciclo') or cycle.get('numero', 1)
            
            # Cycle header
            c.setFillColor(DARK_GREEN)
            c.roundRect(20*mm, y_pos, self.width - 40*mm, 12*mm, 3, fill=1)
            c.setFillColor(white)
            c.setFont('Helvetica-Bold', 12)
            c.drawString(25*mm, y_pos + 4*mm, f"CICLO {cycle_num}")
            
            y_pos -= 15*mm
            
            # Cycle data rows
            data_rows = [
                ("Patrimônio Acumulado", format_currency(cycle.get('patrimonio', 0))),
                ("Parcela Mensal", format_currency(cycle.get('parcela', 0))),
                ("Renda Gerada (Aluguel)", format_currency(cycle.get('aluguel', 0))),
                ("Lucro Líquido Mensal", format_currency(cycle.get('lucro', 0)))
            ]
            
            for label, value in data_rows:
                # Alternating background
                c.setFillColor(LIGHT_GRAY if data_rows.index((label, value)) % 2 == 0 else white)
                c.rect(20*mm, y_pos, self.width - 40*mm, 10*mm, fill=1)
                
                # Label
                c.setFillColor(MEDIUM_GRAY)
                c.setFont('Helvetica', 11)
                c.drawString(25*mm, y_pos + 3*mm, label)
                
                # Value
                c.setFillColor(GOLD)
                c.setFont('Helvetica-Bold', 12)
                c.drawRightString(self.width - 25*mm, y_pos + 3*mm, value)
                
                y_pos -= 10*mm
            
            y_pos -= 10*mm  # Space between cycles
            
        self.draw_footer(c)
        c.showPage()
        
    def create_comparison_page(self, c, casa_data):
        """Create comparison page for Casa journey"""
        self.draw_header_bar(c, "ANÁLISE COMPARATIVA")
        
        credito = casa_data.get('credito', 0)
        investimento = casa_data.get('investimento', 0)
        entrada = casa_data.get('entrada', 0)
        
        # Calculations
        taxa_consorcio = 0.21
        custo_consorcio = credito * (1 + taxa_consorcio)
        prazo_consorcio = 200
        parcela_consorcio = investimento
        entrada_consorcio = entrada or (investimento * 5)
        
        taxa_financiamento = 3.90
        entrada_financiamento = credito * 0.20
        prazo_financiamento = 360
        custo_financiamento = credito * taxa_financiamento
        parcela_financiamento = (custo_financiamento - entrada_financiamento) / prazo_financiamento if prazo_financiamento else 0
        economia = custo_financiamento - custo_consorcio
        
        # Title
        c.setFillColor(DARK)
        c.setFont('Helvetica-Bold', 20)
        c.drawCentredString(self.width/2, self.height - 50*mm, "Consórcio vs Financiamento")
        
        # Credit value
        c.setFillColor(MEDIUM_GRAY)
        c.setFont('Helvetica', 14)
        c.drawCentredString(self.width/2, self.height - 65*mm, "Crédito contratado:")
        c.setFillColor(GOLD)
        c.setFont('Helvetica-Bold', 18)
        c.drawCentredString(self.width/2, self.height - 75*mm, format_currency(credito))
        
        # Comparison table
        y_pos = self.height - 95*mm
        col_widths = [60*mm, 55*mm, 55*mm]
        row_height = 12*mm
        
        # Header row
        c.setFillColor(DARK)
        c.rect(20*mm, y_pos, sum(col_widths), row_height, fill=1)
        c.setFillColor(white)
        c.setFont('Helvetica-Bold', 11)
        c.drawString(25*mm, y_pos + 4*mm, "Item")
        c.drawString(85*mm, y_pos + 4*mm, "Financiamento")
        c.drawString(145*mm, y_pos + 4*mm, "Consórcio")
        
        y_pos -= row_height
        
        # Data rows
        comparison_data = [
            ("Entrada", format_currency(entrada_financiamento), format_currency(entrada_consorcio), RED, GREEN),
            ("Prazo", f"{prazo_financiamento} meses", f"{prazo_consorcio} meses", MEDIUM_GRAY, GREEN),
            ("Parcela Mensal", format_currency(parcela_financiamento), format_currency(parcela_consorcio), RED, GREEN),
            ("Custo Total", format_currency(custo_financiamento), format_currency(custo_consorcio), RED, GREEN)
        ]
        
        for i, (label, fin_val, con_val, fin_color, con_color) in enumerate(comparison_data):
            # Row background
            c.setFillColor(LIGHT_GRAY if i % 2 == 0 else white)
            c.rect(20*mm, y_pos, sum(col_widths), row_height, fill=1)
            
            # Label
            c.setFillColor(DARK)
            c.setFont('Helvetica', 11)
            c.drawString(25*mm, y_pos + 4*mm, label)
            
            # Financiamento value
            c.setFillColor(fin_color)
            c.setFont('Helvetica', 11)
            c.drawString(85*mm, y_pos + 4*mm, fin_val)
            
            # Consórcio value
            c.setFillColor(con_color)
            c.setFont('Helvetica-Bold', 11)
            c.drawString(145*mm, y_pos + 4*mm, con_val)
            
            y_pos -= row_height
        
        # Savings box
        y_pos -= 15*mm
        c.setFillColor(HexColor('#e8f5e9'))
        c.setStrokeColor(GREEN)
        c.setLineWidth(2)
        c.roundRect(30*mm, y_pos - 30*mm, self.width - 60*mm, 40*mm, 8, fill=1, stroke=1)
        
        c.setFillColor(GREEN)
        c.setFont('Helvetica', 12)
        c.drawCentredString(self.width/2, y_pos, "SUA ECONOMIA COM CONSÓRCIO")
        
        c.setFont('Helvetica-Bold', 28)
        c.drawCentredString(self.width/2, y_pos - 20*mm, format_currency(economia))
        
        self.draw_footer(c)
        c.showPage()
        
    def create_commitments_page(self, c):
        """Create commitments page"""
        self.draw_header_bar(c, "COMPROMISSOS")
        
        # Title
        c.setFillColor(DARK)
        c.setFont('Helvetica-Bold', 20)
        c.drawCentredString(self.width/2, self.height - 50*mm, "Compromissos para o Sucesso")
        
        # Intro
        c.setFillColor(LIGHT_GRAY)
        c.roundRect(20*mm, self.height - 85*mm, self.width - 40*mm, 25*mm, 5, fill=1)
        c.setFillColor(GOLD)
        c.rect(20*mm, self.height - 85*mm, 4, 25*mm, fill=1)
        
        c.setFillColor(HexColor('#555555'))
        c.setFont('Helvetica', 11)
        c.drawString(30*mm, self.height - 70*mm, "Para alcançar os resultados projetados, é fundamental manter")
        c.drawString(30*mm, self.height - 80*mm, "estes compromissos durante toda a jornada de investimento.")
        
        # Commitments
        commitments = [
            "Manter o aporte mensal conforme planejado na simulação",
            "Reinvestir a renda gerada para acelerar os resultados",
            "Manter documentação e prazos sempre em dia",
            "Seguir a disciplina financeira e orientações da consultoria",
            "Participar de revisões periódicas da estratégia de investimento"
        ]
        
        y_pos = self.height - 110*mm
        
        for i, text in enumerate(commitments):
            # Background
            c.setFillColor(LIGHT_GRAY)
            c.roundRect(20*mm, y_pos, self.width - 40*mm, 18*mm, 6, fill=1)
            
            # Number circle
            self.draw_gold_circle(c, 35*mm, y_pos + 9*mm, i + 1, 14*mm)
            
            # Text
            c.setFillColor(HexColor('#444444'))
            c.setFont('Helvetica', 11)
            c.drawString(50*mm, y_pos + 6*mm, text)
            
            y_pos -= 25*mm
        
        self.draw_footer(c)
        c.showPage()
        
    def generate(self):
        """Generate the complete PDF"""
        c = canvas.Canvas(self.buffer, pagesize=A4)
        
        journey = self.data.get('journey', 'renda')
        cycles = self.data.get('cycles', [])
        casa_data = self.data.get('casaData', {})
        
        # Cover page
        self.create_cover_page(c)
        
        # Method page (for renda/apos)
        if journey in ['renda', 'apos']:
            self.create_method_page(c)
            
            # Cycles page
            if cycles:
                self.create_cycles_page(c, cycles)
        
        # Comparison page (for casa)
        if journey == 'casa' and casa_data:
            self.create_comparison_page(c, casa_data)
        
        # Commitments page
        self.create_commitments_page(c)
        
        c.save()
        return self.buffer

@app.route('/generate-pdf', methods=['POST', 'OPTIONS'])
def generate_pdf():
    """API endpoint to generate PDF from simulation data"""
    
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Generate PDF
        buffer = BytesIO()
        generator = PDFGenerator(buffer, data)
        generator.generate()
        buffer.seek(0)
        
        journey = data.get('journey', 'simulacao')
        filename = f"Simulacao_CR_Invest_{journey}.pdf"
        
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        print(f"Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'PDF Generator is running'})

if __name__ == '__main__':
    print("=" * 50)
    print("CR Invest PDF Generator")
    print("=" * 50)
    print("Server running on http://localhost:5000")
    print("Ready to generate premium PDFs!")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)
