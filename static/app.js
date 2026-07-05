const btn = document.getElementById("briefingBtn");

btn.onclick = async function () {

    const field = document.getElementById("field").value;
    const professor = document.getElementById("professor").value;
    const result = document.getElementById("result");

    result.innerHTML = "⏳ 최신 뉴스와 논문을 가져오는 중...";

    try {

const response = await fetch(
    "/api/briefing?field=" + field +
    "&professor=" + encodeURIComponent(professor)
);        

const data = await response.json();

        let html = `
            <h2>🎓 ${data.professor} 교수님 브리핑</h2>

            <p style="color:#666;font-size:15px;">
            📅 ${data.date}
            </p>

        <hr>

        <p style="color:#4b6cb7;font-weight:bold;">
        🤖 본 브리핑은 최신 뉴스와 논문을 AI가 분석하여 자동 생성되었습니다.
        </p>

            <div style="background:#eef4ff;padding:15px;border-radius:10px;margin-bottom:20px;">
                ${data.summary.replace(/\n/g,"<br>")}
            </div>
        `;

        // 논문 출력
        html += `<h3>📄 최신 논문</h3>`;

        if (data.papers && data.papers.length > 0) {

            data.papers.forEach(function(paper){

                html += `
                    <p style="margin-bottom:10px;">
                        📄 <a href="${paper.url}" target="_blank">
                            ${paper.title}
                        </a>
                    </p>
                `;

            });

        } else {

            html += `<p>논문이 없습니다.</p>`;

        }

        // 뉴스 출력
        html += `<h3 style="margin-top:25px;">📰 기사 원문</h3>`;

        if (data.articles && data.articles.length > 0) {

            data.articles.forEach(function(article){

                html += `
                    <p style="margin-bottom:10px;">
                        🔹 <a href="${article.url}" target="_blank">
                            ${article.title}
                        </a>
                    </p>
                `;

            });

        } else {

            html += `<p>뉴스가 없습니다.</p>`;

        }

        result.innerHTML = html;

    } catch (error) {

        console.error(error);

        result.innerHTML = "❌ 오류가 발생했습니다.";

    }

}

window.onload = function () {

    document.getElementById("downloadBtn").onclick = function () {

        const element = document.getElementById("result");

        const professor =
            document.getElementById("professor").value || "교수님";

        const today = new Date().toISOString().slice(0,10);

        const opt = {
            margin: 10,
            filename: `${professor}_ProfessorBrief_${today}.pdf`,
            image: {
                type: "jpeg",
                quality: 0.98
            },
            html2canvas: {
                scale: 2
            },
            jsPDF: {
                unit: "mm",
                format: "a4",
                orientation: "portrait"
            }
        };

        html2pdf()
            .set(opt)
            .from(element)
            .save();

    };

};