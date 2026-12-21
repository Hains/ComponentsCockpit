# Language extension for distutils Python scripts. Based on this concept:
# http://wiki.maemo.org/Internationalize_a_Python_application

import os

for lang in os.listdir("po"):
	lc = os.path.join("src", "local", lang[:-3], 'LC_MESSAGES')
	if lang.endswith('.po'):
		if not os.path.exists(lc):
			os.makedirs(lc)
		src = os.path.join("po", lang)
		dest = os.path.join(lc, lang[:-2] + 'mo')
		print("Language compile %s -> %s" % (src, dest))
		if os.system("msgfmt '%s' -o '%s'" % (src, dest)) != 0:
			raise Exception("Failed to compile: " + src)
