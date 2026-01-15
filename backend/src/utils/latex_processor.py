from pathlib import Path
import tempfile
import subprocess
from typing import Dict, Any
import asyncio


class LaTeXProcessor:
    """Process LaTeX templates and generate PDF resumes"""

    def __init__(self, template_path: Path):
        self.template_path = template_path
        if not self.template_path.exists():
            raise FileNotFoundError(f"LaTeX template not found: {template_path}")

    async def render_resume(self, resume_data: Dict[str, Any]) -> bytes:
        """Render LaTeX template with resume data and return PDF bytes"""
        try:
            # Read template
            template_content = self.template_path.read_text()

            # Fill template with data
            filled_content = self._fill_template(template_content, resume_data)

            # Compile to PDF
            pdf_bytes = await self._compile_latex(filled_content)

            return pdf_bytes

        except Exception as e:
            raise Exception(f"LaTeX processing failed: {str(e)}")

    def _fill_template(self, template_content: str, data: Dict[str, Any]) -> str:
        """Fill LaTeX template with resume data"""
        # Contact information
        contact = data.get("contact", {})
        template_content = template_content.replace(
            "Jane Doe", contact.get("name", "Jane Doe")
        )
        template_content = template_content.replace(
            "Anycity, Anystate, Anycountry",
            contact.get("location", "Anycity, Anystate, Anycountry"),
        )

        # Email and phone
        if contact.get("email"):
            template_content = template_content.replace(
                "jane.doe@anymail.com", contact.get("email")
            )
        if contact.get("phone"):
            template_content = template_content.replace(
                "5555555555", contact.get("phone")
            )

        # URLs
        if contact.get("github"):
            template_content = template_content.replace(
                "https://github.com/jane-doe", contact.get("github")
            )

        # Summary
        summary = data.get("summary", "")
        if summary:
            template_content = template_content.replace(
                "I am a highly skilled web developer with over \textbf{3 years of experience}",
                summary,
            )

        # Skills
        skills = data.get("skills", [])
        if skills:
            skills_text = ", ".join(skills)
            template_content = template_content.replace(
                "JavaScript, PHP, Java, HTML, CSS", skills_text
            )

        # Experience section
        experience = data.get("experience", [])
        if experience:
            exp_text = self._format_experience(experience)
            # Replace the experience section
            start_marker = r"\section{Experience}"
            end_marker = r"\section{Education}"
            start_idx = template_content.find(start_marker)
            end_idx = template_content.find(end_marker)

            if start_idx != -1 and end_idx != -1:
                new_exp_section = f"{start_marker}\n{exp_text}\n\n{end_marker}"
                template_content = (
                    template_content[:start_idx]
                    + new_exp_section
                    + template_content[end_idx:]
                )

        # Education section
        education = data.get("education", [])
        if education:
            edu_text = self._format_education(education)
            # Replace the education section
            start_marker = r"\section{Education}"
            end_marker = r"\section{Projects}"
            start_idx = template_content.find(start_marker)
            end_idx = template_content.find(end_marker)

            if start_idx != -1 and end_idx != -1:
                new_edu_section = f"{start_marker}\n{edu_text}\n\n{end_marker}"
                template_content = (
                    template_content[:start_idx]
                    + new_edu_section
                    + template_content[end_idx:]
                )

        # Projects section
        projects = data.get("projects", [])
        if projects:
            proj_text = self._format_projects(projects)
            # Replace the projects section
            start_marker = r"\section{Projects}"
            end_marker = r"\section{Certifications}"
            start_idx = template_content.find(start_marker)
            end_idx = template_content.find(end_marker)

            if start_idx != -1 and end_idx != -1:
                new_proj_section = f"{start_marker}\n{proj_text}\n\n{end_marker}"
                template_content = (
                    template_content[:start_idx]
                    + new_proj_section
                    + template_content[end_idx:]
                )

        return template_content

    def _format_experience(self, experience_list: list) -> str:
        """Format experience entries for LaTeX"""
        lines = ["\\resumeHeadingListStart{}"]

        for exp in experience_list:
            company = exp.get("company", "Company")
            position = exp.get("position", "Position")
            location = exp.get("location", "Location")
            dates = exp.get("dates", "Dates")

            lines.append(f"  \\resumeQuadHeading{{{position}}}{{{dates}}}")
            lines.append(f"  {{{company}}}{{{location}}}")

            achievements = exp.get("achievements", [])
            if achievements:
                lines.append("    \\resumeItemListStart{}")
                for achievement in achievements:
                    lines.append(f"      \\resumeItem{{{achievement}}}")
                lines.append("    \\resumeItemListEnd{}")

        lines.append("\\resumeHeadingListEnd{}")
        return "\n".join(lines)

    def _format_education(self, education_list: list) -> str:
        """Format education entries for LaTeX"""
        lines = ["\\resumeHeadingListStart{}"]

        for edu in education_list:
            institution = edu.get("institution", "Institution")
            degree = edu.get("degree", "Degree")
            location = edu.get("location", "Location")
            dates = edu.get("dates", "Dates")

            lines.append(f"    \\resumeQuadHeading{{{institution}}}{{{location}}}")
            lines.append(f"    {{{degree}}}{{{dates}}}")

        lines.append("  \\resumeHeadingListEnd{}")
        return "\n".join(lines)

    def _format_projects(self, projects_list: list) -> str:
        """Format project entries for LaTeX"""
        lines = ["  \\resumeHeadingListStart{}"]

        for project in projects_list:
            name = project.get("name", "Project Name")
            technologies = ", ".join(project.get("technologies", []))

            lines.append(
                f"    \\resumeTrioHeading{{{name}}}{{{technologies}}}{{Source Code}}"
            )

            achievements = project.get("achievements", [])
            if achievements:
                lines.append("      \\resumeItemListStart{}")
                for achievement in achievements:
                    lines.append(f"        \\resumeItem{{{achievement}}}")
                lines.append("      \\resumeItemListEnd{}")

            description = project.get("description", "")
            if description:
                lines.append(f"        \\resumeItem{{{description}}}")

        lines.append("  \\resumeHeadingListEnd{}")
        return "\n".join(lines)

    async def _compile_latex(self, latex_content: str) -> bytes:
        """Compile LaTeX content to PDF using pdflatex"""
        # Run compilation in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._compile_latex_sync, latex_content)

    def _compile_latex_sync(self, latex_content: str) -> bytes:
        """Synchronous LaTeX compilation"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            tex_file = Path(tmp_dir) / "resume.tex"
            tex_file.write_text(latex_content)

            # Run pdflatex twice for proper cross-references
            for _ in range(2):
                result = subprocess.run(
                    [
                        "pdflatex",
                        "-interaction=nonstopmode",
                        "-output-directory",
                        tmp_dir,
                        tex_file.name,
                    ],
                    capture_output=True,
                    text=True,
                    cwd=tmp_dir,
                )

                if result.returncode != 0:
                    error_msg = result.stderr if result.stderr else result.stdout
                    raise Exception(f"LaTeX compilation failed: {error_msg}")

            pdf_file = tex_file.with_suffix(".pdf")
            if not pdf_file.exists():
                raise Exception("PDF file was not generated")

            return pdf_file.read_bytes()
