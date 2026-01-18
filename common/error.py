# -*- coding: utf-8 -*-

import os
import xlrd
from collections import namedtuple

from common import utils


def print_error(self):
	log = "\t ------ "
	if self.excel or self.sheet:
		excel_name = os.path.split(self.excel)[-1]
		log += "[excel: {} - sheet: {}]\t".format(str(excel_name.encode("utf-8")), str(self.sheet.encode("utf-8")))

	if self.row or self.col:
		log += "[row: {} - col: {}]\t".format(str(self.row), str(self.col))

	if self.pk:
		log += "[pk: {}]\t".format(self.pk)

	log += self.err
	return log


Error = namedtuple('Error', ['err', 'excel', 'sheet', 'row', 'col', 'pk'])
Error.__str__ = print_error


class ErrorMgr(utils.Singleton):
	def init(self):
		self.errors = []

	def add_error(self, err="", excel="", sheet="", row=None, col=None, pk=None):
		if col is not None:
			col = xlrd.colname(col)
		if row is not None:
			row += 1

		err = Error(err, excel, sheet, row, col, pk)
		self.errors.append(err)
		return err


def gen_error(err="", excel="", sheet="", row=None, col=None, pk=None):
	return ErrorMgr().add_error(err, excel, sheet, row, col, pk)


def get_err_cnt():
	return len(ErrorMgr().errors)


def show_all_errors():
	print("\n==================== errors ====================")
	for err in ErrorMgr().errors:
		print(err)
	print("==================== errors ====================\n")

