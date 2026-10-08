
**********************************************
JINJA TEMPLATE/HTML DOCUMENT CONVENTIONS/NOTES
**********************************************

All pages are expected to (so far) inherit from one 'base' page, base.html. 
	Teacher view pages inherit from student view pages, and strictly provide CRUD privileges and the ability to freely swap views
	This base.html page also uses one 'base' css file, base.css.
		The <head> tag of base.html contains a jinja block (called 'head') where additional style sheets can be linked to specific pages as needed.
		All css files are stored in the 'static' folder, and should be referenced in <link> tags using the 'url_for()' function and jinja syntax. 
			For example, href="{{ url_for('static', filename='base.css') }}

All jinja blocks are named for the tags surrounding them. 
For example, a block named 'title' exists within a <title> tag, 'head' within a <head> tag in base.html.
	For more clearer indication of their location within the HTML, the last tag 'away from' one of the following 'page-unique' tags...
	<title>, <head>, <header>, <nav>, <main>, and <footer> 
	...is included in the block name, along with said 'page-unique' tag.
	For example, 'headerh1' is directly within the h1 tag in the header section, 
	and 'navli1', 'navli2', and 'navli3' are all directly within 3 different <li> tags in the nav section in base.html.
	
If a block has a 'single-tag' name, it is either a direct replacement of OR an addendum to existing content within the tag, check the parent template to see.
If a block has a 'multi-tag' name, it is always a direct replacement of existing content immediately within the last tag in the name.
	If a block name ends in a number, it is referencing a tag that repeats within a 'page-unique' tag, most commonly the <li> tag for lists.
