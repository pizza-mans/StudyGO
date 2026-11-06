
===================================================================================================
================= JINJA TEMPLATE/HTML/CSS DOCUMENT CONVENTIONS/NOTES ==============================
===================================================================================================



********************** TEMPLATE INHERITANCE ***************

All pages (directly or indirectly) inherit from base.html.
	1. All teacher pages inherit from baseTeacher.html.
	
	2. All student pages inherit from baseStudent.html.



********************** CSS INFO ***************************

base.html links one 'base' stylesheet, base.css.
	1. The <head> tag of base.html contains a jinja block (called 'head').
	
	2. This can be overridden in child templates to apply additional styles within a <style> tag or from another stylesheet with a <link> tag.
	
	3. All css files are stored in the 'static' folder.
		a. Reference them in <link> tags using the 'url_for()' function within jinja brackets.		
			i. Example: href="{{ url_for('static', filename='base.css') }}"



**************** JINJA BLOCK NAMING ***********************

All jinja blocks are named after:
	1. The page-unique tag they exist directly within (<title>, <head>, <header>, <nav>, <main>, and <footer>).
		a. Example: A block named 'title' exists directly within the <title> tag.
		
	2. The 'closest' page-unique tag they indirectly exist within, followed by the tag they exist directly within.
		a. Example: A block named 'headerh1' is directly within the h1 tag in the header section.
		
	3. The specific feature they are meant to configure in the area of the page it's meant to be.
		a. Example: A block named 'linkToCoursesHeader' is meant to configure a link to course feed that exists in the page header.

GENERALLY:
	1. If a block has a 'single-tag' name, it is either a 'direct replacement of' OR an 'addendum to' any existing content within the tag, check the parent template to see.
		a. Example: The head, main, and footer blocks in base.html are addendums to some existing content within <head>, <main>, and <footer> tags, respectively.
		
		b. Example: The title and nav blocks are direct replacements of all existing content within <title> and <nav> tags, respectively.
		
	2. If a block has a 'multi-tag' name, it is always a 'direct replacement of' all existing content immediately within the last tag in the name.
	
	3. If a block name ends in a number (that isn't part of a tag name, like <h1> through <h6>), it is referencing a tag that repeats within a 'page-unique' tag, most commonly the <li> tag for lists.
